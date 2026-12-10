"""Shared Segment Anything loader for page tap regions (Dec 2026: the rotoscope cutter is the default).
  predictor()  -> SamPredictor with the same .set_image / .predict API either way.
  HL_MODEL=mobile (default): MobileSAM vit_t, the cutter of the video rotoscope system (tools/video/setup.sh
                             clones it; ~2 s a page, ~1 GB memory, so a whole book cuts in one process).
  HL_MODEL=vit_h           : the original SAM vit_h (WORK/../sam/vit_h.pth, ~6 GB, minutes a page); use
                             only when a MobileSAM cut is worse on the close-up sheet.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOBILE = os.environ.get('MOBILESAM', '/home/claude/work/MobileSAM')
_P = {}
def model_name(): return os.environ.get('HL_MODEL', 'mobile')
def predictor(vit_h_ckpt=None):
    name = model_name()
    if name in _P: return _P[name]
    import torch; torch.set_grad_enabled(False)
    if name == 'mobile':
        sys.path[:0] = [os.path.join(HERE, '..', 'video', 'shim'), MOBILE]
        from mobile_sam import sam_model_registry, SamPredictor
        m = sam_model_registry['vit_t'](checkpoint=f'{MOBILE}/weights/mobile_sam.pt').eval()
    else:
        from segment_anything import sam_model_registry, SamPredictor
        with torch.device('meta'): m = sam_model_registry['vit_h'](checkpoint=None)
        m.load_state_dict(torch.load(vit_h_ckpt, mmap=True, weights_only=True, map_location='cpu'), assign=True); m.eval()
    _P[name] = SamPredictor(m); return _P[name]
