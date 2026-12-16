# -*- coding: utf-8 -*-
"""Small PyTorch TCN / PatchTST prototypes for module-two rate modelling."""
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader


class CausalBlock(nn.Module):
    def __init__(self, channels, kernel_size, dilation, dropout=0.1):
        super().__init__()
        pad = (kernel_size - 1) * dilation
        self.pad = pad
        self.conv1 = nn.Conv1d(channels, channels, kernel_size, dilation=dilation, padding=pad)
        self.conv2 = nn.Conv1d(channels, channels, kernel_size, dilation=dilation, padding=pad)
        self.norm1 = nn.GroupNorm(1, channels)
        self.norm2 = nn.GroupNorm(1, channels)
        self.drop = nn.Dropout(dropout)
        self.act = nn.GELU()
        self.down = nn.Conv1d(channels, channels, 1) if channels else nn.Identity()

    def forward(self, x):
        y = self.conv1(x)[..., : x.shape[-1]]
        y = self.act(self.norm1(y))
        y = self.drop(y)
        y = self.conv2(y)[..., : x.shape[-1]]
        y = self.norm2(y)
        y = self.drop(y)
        return self.act(y + self.down(x))


class TCN(nn.Module):
    def __init__(self, seq_len=24, channels=32, kernel_size=3, dropout=0.1,
                 dilations=(1, 2, 4, 8)):
        super().__init__()
        self.seq_len = seq_len
        self.stem = nn.Conv1d(1, channels, 1)
        self.blocks = nn.ModuleList([
            CausalBlock(channels, kernel_size, d, dropout=dropout) for d in dilations
        ])
        self.head = nn.Sequential(nn.LayerNorm(channels), nn.Linear(channels, 1))

    def forward(self, x):
        # x: (B, W)
        h = self.stem(x.unsqueeze(1))
        for b in self.blocks:
            h = b(h)
        return self.head(h[:, :, -1]).squeeze(-1)


class PatchTST(nn.Module):
    def __init__(self, seq_len=24, patch_len=6, stride=3, d_model=32,
                 n_heads=4, n_layers=2, dropout=0.1):
        super().__init__()
        self.seq_len = seq_len
        self.patch_len = patch_len
        self.stride = stride
        self.n_patches = (seq_len - patch_len) // stride + 1
        self.embed = nn.Linear(patch_len, d_model)
        self.pos = nn.Parameter(torch.zeros(1, self.n_patches, d_model))
        nn.init.trunc_normal_(self.pos, std=0.02)
        layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=n_heads, dim_feedforward=d_model * 2,
            dropout=dropout, activation="gelu", batch_first=True, norm_first=True
        )
        self.encoder = nn.TransformerEncoder(layer, num_layers=n_layers,
                                             enable_nested_tensor=False)
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(self.n_patches * d_model, 1)

    def forward(self, x):
        # x: (B, W) -> overlapping patches (B, P, patch_len)
        patches = x.unfold(1, self.patch_len, self.stride)
        h = self.embed(patches) + self.pos
        h = self.encoder(h)
        h = self.norm(h).reshape(h.shape[0], -1)
        return self.head(h).squeeze(-1)


def train_one(model, Xtr, ytr, Xval=None, yval=None, max_epochs=100,
              batch_size=256, lr=1e-3, patience=12, seed=42, verbose=False):
    """Train with AdamW + early stopping; return (model, best_epoch, best_val)."""
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = model.float()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    ds = TensorDataset(torch.tensor(Xtr, dtype=torch.float32),
                       torch.tensor(ytr, dtype=torch.float32))
    dl = DataLoader(ds, batch_size=batch_size, shuffle=True, drop_last=False)
    xtr_t = torch.tensor(Xtr, dtype=torch.float32)
    ytr_t = torch.tensor(ytr, dtype=torch.float32)
    xval_t = torch.tensor(Xval, dtype=torch.float32) if Xval is not None else None
    yval_t = torch.tensor(yval, dtype=torch.float32) if yval is not None else None

    best_state = None
    best_epoch = 0
    best_val = float("inf")
    bad = 0
    for epoch in range(1, max_epochs + 1):
        model.train()
        for xb, yb in dl:
            opt.zero_grad()
            pred = model(xb)
            loss = loss_fn(pred, yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 3.0)
            opt.step()
        if xval_t is not None:
            model.eval()
            with torch.no_grad():
                val = float(loss_fn(model(xval_t), yval_t).item())
            if val < best_val - 1e-5:
                best_val = val
                best_epoch = epoch
                best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
                bad = 0
            else:
                bad += 1
            if verbose and (epoch == 1 or epoch % 20 == 0):
                print(f"  epoch {epoch:3d} val_mse {val:.5f} best {best_val:.5f}@{best_epoch}")
            if bad >= patience:
                break
        else:
            best_epoch = epoch
    if best_state is not None:
        model.load_state_dict(best_state)
    model.eval()
    return model, best_epoch, best_val


def refit_epochs(X, y, model_factory, epochs, batch_size=256, lr=1e-3, seed=42):
    """Train a fresh model for a fixed epoch count (used after early stopping)."""
    torch.manual_seed(seed)
    model = model_factory().float()
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    ds = TensorDataset(torch.tensor(X, dtype=torch.float32),
                       torch.tensor(y, dtype=torch.float32))
    dl = DataLoader(ds, batch_size=batch_size, shuffle=True, drop_last=False)
    for _ in range(max(1, epochs)):
        model.train()
        for xb, yb in dl:
            opt.zero_grad()
            loss = loss_fn(model(xb), yb)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 3.0)
            opt.step()
    model.eval()
    return model
