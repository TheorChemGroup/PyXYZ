import networkx as nx
import numpy as np
from copy import deepcopy

from .cpppart import cpppart as base

class Molecule:
    def __init__(self, start_obj):
        if not isinstance(start_obj, base.MolProxy):
            raise RuntimeError("Molecule should be initialized from MolProxy")
        
        self.G = nx.Graph(start_obj.get_connectivity())
        xyz = start_obj.xyz
        for i in self.G.nodes:
            self.G.nodes[i]['xyz'] = xyz[i, :]

    def set_orientation(self, U, new_center):
        n_atoms = self.G.number_of_nodes()
        my_center = np.zeros(3)
        for node in self.G.nodes:
            my_center += self.G.nodes[node]['xyz']
        my_center /= n_atoms
        for node in self.G.nodes:
            self.G.nodes[node]['xyz'] -= my_center
            self.G.nodes[node]['xyz'] = self.G.nodes[node]['xyz'] @ U
            self.G.nodes[node]['xyz'] += new_center

    def __add__(self, other):
        res = deepcopy(other)
        n_reserve = self.G.number_of_nodes()
        mapping = {}
        for node in res.G.nodes:
            mapping[node] = n_reserve + node
        res.G = nx.relabel_nodes(res.G, mapping)
        res.G = nx.compose(res.G, self.G)
        return res
    
    def write_sdf(self, fname):
        lines = ["", "", ""]
        lines.append("%3d%3d  0  0  0  0  0  0  0  0999 V2000" % (self.G.number_of_nodes(), self.G.number_of_edges()))
        for i in range(self.G.number_of_nodes()):
            lines.append("%10.4f%10.4f%10.4f%3s  0  0  0  0  0  0  0  0  0  0  0  0" % (
                self.G.nodes[i]['xyz'][0],
                self.G.nodes[i]['xyz'][1],
                self.G.nodes[i]['xyz'][2],
                self.G.nodes[i]['symbol']))

        for edge in self.G.edges:
            lines.append("%3s%3s%3s  0" % (edge[0] + 1,
                                           edge[1] + 1,
                                           1))
        lines.append("M  END\n")

        with open(fname, "w") as f:
            f.write("\n".join(lines))

    def as_xyz(self):
        xyzs = []
        syms = []
        for atom in range(self.G.number_of_nodes()):
            xyzs.append(self.G.nodes[atom]['xyz'])
            syms.append(self.G.nodes[atom]['symbol'])
        return xyzs, syms
