import sys, runpy, importlib.abc, importlib.machinery
class Block(importlib.abc.MetaPathFinder):
    def find_spec(self, name, path, target=None):
        if name == 'torchvision' or name.startswith('torchvision.'): raise ImportError('torchvision hidden')
        return None
sys.meta_path.insert(0, Block())
import importlib.util as u; _f = u.find_spec
def fs(name, *a, **k):
    if name == 'torchvision' or name.startswith('torchvision.'): return None
    return _f(name, *a, **k)
u.find_spec = fs
sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')
