import os
from typing import Any, Tuple, List, Callable

from .. import base, H2KC, KC2H

DOUBLE_THR = 1e-6

def is_float(inp: Any) -> bool:
    if isinstance(inp, str):
        is_float = False
        try:
            float(inp)
            is_float = True
        except:
            pass
        return is_float
    else:
        return isinstance(inp, float) or isinstance(inp, int)


def is_int(inp: Any) -> bool:
    if isinstance(inp, str):
        is_int = False
        try:
            int(inp)
            is_int = True
        except:
            pass
        return is_int
    else:
        return isinstance(inp, int)


def match_lists(a: List, b: List) -> bool:
    # print("{} vs. {}".format(repr(a), repr(b)))
    assert len(a) == len(b), "Sizes f={}, myf={}".format(len(a), len(b))
    if len(a) == 0:
        print("Len {} vs. {}".format(repr(a), repr(b)))
        return True
    okay = True
    for item_a, item_b in zip(a, b):
        if isinstance(item_a, list) and isinstance(item_b, list):
            # if not match_lists(item_a, item_b):
            #     print("Lists {} vs. {}".format(repr(item_a), repr(item_b)))
            okay = okay and match_lists(item_a, item_b)
        elif is_int(item_a) and is_int(item_b):
            # if not a == b:
            #     print("Ints {} vs. {}".format(repr(item_a), repr(item_b)))
            okay = okay and (a == b)
        elif is_float(item_a) and is_float(item_b):
            if not (abs(item_a - item_b) < DOUBLE_THR):
                print("Floats {} vs. {}".format(repr(item_a), repr(item_b)))
            okay = okay and (abs(item_a - item_b) < DOUBLE_THR)
        else:
            raise RuntimeError("Unexpected types of {} and {}".format(repr(a), repr(b)))
    return okay


class FailedTestError(Exception):
    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


class GenericTest:
    def __init__(
            self,
            name: str,
            action: Callable,
            validator: Callable,
            raise_on_failed: bool=True
        ) -> None:
        self.name = name
        self.action = action
        self.validator = validator
        self.raise_on_failed = raise_on_failed
    
    def __call__(
            self,
            input: dict={},
            **settings
        ) -> Tuple[dict, dict]:
        result: dict
        upd_settings: dict
        result, upd_settings = self.action(input=input, **settings)
        return result, upd_settings

    def run_test(
            self,
            input: dict={},
            **settings
        ) -> bool:
        result: dict
        result, _ = self(input=input, **settings)
        validation_result: bool = self.validator(input=input, result=result, **settings)
        if self.raise_on_failed and (not validation_result):
            raise FailedTestError(f"Failed the test '{self.name}' (settings={settings})")


# SIMPLE TESTS
def empty_confpool_action(input, **settings):
    assert input == {}
    return (base.Confpool(), settings)

def empty_confpool_validation(input, result, **settings):
    return len(result) == 0 and result.is_empty()

empty_confpool = GenericTest(
    name='Create empty confpool',
    action=empty_confpool_action,
    validator=empty_confpool_validation
)

def run_tests():
    curdir = os.path.dirname(os.path.realpath(__file__))
    def to_abs(path):
        return os.path.join(curdir, path)
    print("Running tests...")

    empty_confpool.run_test()



# def run_tests():
#     curdir = os.path.dirname(os.path.realpath(__file__))
#     def to_abs(path):
#         return os.path.join(curdir, path)
#     print("Running tests...")

#     p = base.Confpool()
#     p.include_from_file(to_abs("hydrogen_atom.xyz"))
#     assert p.size == 1

#     p = base.Confpool()
#     p.include_from_file(to_abs("aminoacid_single.xyz"))
#     p.filter(lambda m: m.l(1, 19) < 2.0)
#     assert p.size == 0

#     p = base.Confpool()
#     p.include_from_file(to_abs("aminoacid_ensemble.xyz"))
#     p["Energy"] = lambda m: float(m.descr.strip())
#     p.upper_cutoff("Energy", 5.0 * KC2H)
#     p.descr = lambda m: "Conf #{}; Energy = {:9f} a.u.".format(m.idx + 1, m["Energy"])
#     p.float_from_descr("Energy_check", 1)
#     assert match_lists(p["Energy"], p["Energy_check"]), f'{p["Energy"]} vs.\n {p["Energy_check"]}'
#     p.filter(lambda m: m.l(1, 19) < 2.0)

#     p.sort("Energy")
#     p.descr = lambda m: "Energy = {}".format(m["Energy"])
#     p.save_xyz(to_abs("aminoacid_ensemble_current.xyz"))
#     assert p.size == 2
#     assert len(repr(p[0].xyz)) > 0
#     assert len(repr(p[1].xyz)) > 0
#     ref_data = open(to_abs("aminoacid_ensemble_ref.xyz"), 'r').read()
#     current_data = open(to_abs("aminoacid_ensemble_current.xyz"), 'r').read()
#     assert ref_data == current_data

#     p = base.Confpool()
#     p.include_from_file(to_abs("crest_conformersA.xyz"))
#     p.include_from_file(to_abs("crest_conformersB.xyz"))
#     assert p.size == 365
#     n_del = 0
#     p["Energy"] = lambda m: float(m.descr.strip())
#     n_del += p.upper_cutoff("Energy", 5.0 * KC2H)
#     assert n_del == 62
#     p_new = p.sort("Energy", inplace=False)
#     p.sort("Energy")
#     # assert match_lists(p["Energy"], p_new["Energy"])
#     # p.generate_connectivity(0, mult=1.3, sdf_name=to_abs('test_topology.sdf'), ignore_elements=['HCarbon'], add_bonds=[[13, 23]])
#     # p.generate_isomorphisms()
#     # n_del += p.rmsd_filter(0.3)['DelCount']
#     # p.descr = lambda m: "Conf #{}; Energy = {:6f} a.u.".format(m.idx + 1, m["Energy"])
#     # expected_n_del = 330
#     # assert n_del == expected_n_del, f"Expected = {expected_n_del}, Actual = {n_del}"

#     # p["H2O dist"] = lambda m: m.l(26, 27)
#     # for i in range(p.size):
#     #     assert isinstance(p[i].l(26, 27), float)
#     # assert p.count(lambda m: m["H2O dist"] < 1.8) == 27

#     # def quality_check(m):
#     #     if m["H2O dist"] < 1.8:
#     #         comment = "Nice"
#     #     else:
#     #         comment = "Garbage"
#     #     return "{}; E={:3f} a.u.".format(comment, m["Energy"])
#     # p.descr = quality_check
#     # assert p[0].descr == "Nice; E=-45.344433 a.u."

#     # hbond_condition = lambda m: m.l(25, 10) < 2.0 and m.v(24, 25, 10) > 150.0 and abs(m.z(26, 23, 24, 25)) > 120.0
#     # num = p.count(hbond_condition)
#     # assert num == 5
#     # p.filter(hbond_condition)

#     min_ener = min(p["Energy"]) # p["Energy"] creates a list of floats
#     p["E.Rel"] = lambda m: H2KC * (m["Energy"] - min_ener)
#     p.descr = lambda m: "{}; E(rel.)={:3f} kcal/mol".format(m.descr, m["E.Rel"])
#     p.save_xyz(to_abs('check.xyz'))

#     p = base.Confpool()
#     p.include_from_file(to_abs("crest_conformersA.xyz"))
#     p.include_from_file(to_abs("crest_conformersB.xyz"))
#     p["Energy"] = lambda m: float(m.descr.strip())
#     p.sort("Energy")
#     p.generate_connectivity(0, mult=1.3, sdf_name=to_abs('test_topology.sdf'), ignore_elements=['HCarbon'], add_bonds=[[13, 23]])
#     p.generate_isomorphisms()
#     rmsd_res = p.rmsd_filter(0.3)
#     newp = base.Confpool()
#     newp.include_subset(p, [rmsd_res["MinRMSD_pairA"], rmsd_res["MinRMSD_pairB"]])
#     assert p.get_rmsd_matrix().shape == (p.size, p.size)
#     assert newp.size == 2
#     assert rmsd_res["MinRMSD_pairA"] == 18
#     assert rmsd_res["MinRMSD_pairB"] == 8
#     n_deleted = rmsd_res['DelCount']
#     p = base.Confpool()
#     p.include_from_file(to_abs("crest_conformersA.xyz"))
#     p.include_from_file(to_abs("crest_conformersB.xyz"))
#     p["Energy"] = lambda m: float(m.descr.strip())
#     p.sort("Energy")
#     p.generate_connectivity(0, mult=1.3, sdf_name=to_abs('test_topology.sdf'), ignore_elements=['HCarbon'], add_bonds=[[13, 23]])
#     p.generate_isomorphisms()
#     rmsd_matrix = p.get_rmsd_matrix()
#     rmsd_res = p.rmsd_filter(0.3, rmsd_matrix=rmsd_matrix)
#     assert rmsd_res['DelCount'] == n_deleted

#     for i in range(p.size):
#         if hbond_condition(p[i]) and p[i].l(26, 27) < 1.8:
#             p[i]["MyCondition"] = 1.0
#         else:
#             p[i]["MyCondition"] = 0.0
#     assert isinstance(p.as_table(), dict)

#     print("Tests were completed successfully.")
