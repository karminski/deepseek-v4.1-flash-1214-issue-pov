"""Unit check for Runner._projector (no model weights needed)."""

import torch

from pov.local.probe import Runner

torch.manual_seed(0)
h = torch.randn(1, 7, 4, 16)
d = torch.randn(64)
d = d / d.norm()
out = Runner._projector(d)(h)
flat = out[0].reshape(7, -1)
assert torch.allclose(out[0, 0], h[0, 0]), "BOS must be untouched"
assert (flat[1:] @ d).abs().max() < 1e-5, "direction must be removed at non-BOS positions"
assert not torch.equal(out, h) and h.shape == out.shape
out_all = Runner._projector_all(d)(h)
assert out_all.shape == h.shape and (out_all[0].reshape(7, -1) @ d).abs().max() < 1e-5
assert torch.allclose(out_all[0, 1:], out[0, 1:], atol=1e-6)
d2 = torch.randn(64)
q, _ = torch.linalg.qr(torch.stack([d, d2 / d2.norm()]).T)
basis = q.T.contiguous()
out_sub = Runner._subspace_projector(basis)(h)
flat_sub = out_sub[0].reshape(7, -1)
assert (flat_sub @ d).abs().max() < 1e-4 and (flat_sub @ d2).abs().max() < 1e-4
print("projector ok; residual component along d after edit:", float((flat[1:] @ d).abs().max()))
