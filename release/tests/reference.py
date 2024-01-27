import numpy as np
from typing import List, Dict, Callable


class MolProxyRef:
    def __init__(self, origin: 'RefConfpool', index: int) -> None:
        self.origin = origin
        self.index = index

    def __getattr__(self, name: str) -> str | np.ndarray:
        if name == 'descr':
            return self.origin.descrs[self.index]
        elif name == 'xyz':
            return self.origin.xyzs[self.index]



class RefConfpool:
    def __init__(self) -> None:
        self.xyzs: List[List[np.ndarray]] = []
        self.syms: List[List[str]] = []
        self.descrs: List[str] = []
        self.keys: Dict[str, List[float]] = {}

    def confpool_check(self) -> None:
        xyz_size = len(self.xyzs)
        assert len(self.syms) == xyz_size
        assert len(self.descrs) == xyz_size
        for key, value_list in self.keys.items():
            assert len(value_list) == xyz_size

        all_symbols = set(
            tuple(syms)
            for syms in self.syms
        )
        assert len(all_symbols) == 0 or len(all_symbols) == 1, \
            f"Atom symbols do not meet Confpool requirements: {repr(all_symbols)}"

    def load_from_xyz(self, filename: str):
        self.confpool_check()

        with open(filename, 'r') as f:
            lines = f.readlines()

        cur_index = 0
        while (cur_index < len(lines) - 1) and len(lines[cur_index].strip()) > 1:
            natoms = int(lines[cur_index].replace('\n', ''))

            cur_index += 1
            self.descrs.append(lines[cur_index].replace('\n', ''))

            cur_index += 1
            new_xyz = []
            new_syms = []
            for i in range(natoms):
                parts = lines[cur_index].replace('\n', '').split()
                new_xyz.append(np.array([float(parts[1]),
                                         float(parts[2]),
                                         float(parts[3])]))
                new_syms.append(parts[0])
                cur_index += 1
            self.xyzs.append(new_xyz)
            self.syms.append(new_syms)
        self.confpool_check()
    
    def get_universal_atom_symbols(self):
        self.confpool_check()
        return self.syms[0]
    
    def __len__(self) -> int:
        self.confpool_check()
        return len(self.xyzs)
    
    def __getitem__(self, key: str | int) -> MolProxyRef | List[float]:
        self.confpool_check()
        if isinstance(key, int):
            return MolProxyRef(self, key)
        elif isinstance(key, str):
            return self.keys[key]
        else:
            raise Exception(f"Type '{type(key)}' is not supported")

    def __setitem__(self, key: str, func: Callable[[MolProxyRef], float]) -> None:
        self.confpool_check()
        self.keys[key] = [
            func(MolProxyRef(self, i))
            for i in range(len(self))
        ]
        self.confpool_check()

    def __iter__(self):
        self.confpool_check()
        return [
            MolProxyRef()
            for i in range(len(self))
        ].__iter__()
