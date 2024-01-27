import os
from typing import Any, Tuple, List, Dict, Callable

from pyxyz import Confpool
from reference import RefConfpool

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
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(self.message)


class ValidationMethod:
    def __init__(self, func: Callable[..., bool]) -> None:
        self.func = func
    
    def __call__(self, **kwargs) -> bool:
        return self.func(**kwargs)

    def __add__(self, other: 'ValidationMethod') -> 'ValidationMethod':
        combined_validator = lambda **kwargs: self(**kwargs) and other(**kwargs)
        result = ValidationMethod(func=combined_validator)
        return result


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
        validation_result: bool = self.validator(input=input, result=result, **upd_settings)
        if self.raise_on_failed and (not validation_result):
            raise FailedTestError(f"Failed the test '{self.name}' (settings={settings})")
        return result, upd_settings

    def __add__(self, other: 'GenericTest') -> 'GenericTest':
        def combined_action(input, **settings):
            result, new_settings = self(input=input, **settings)
            final_result, final_settings = other(input=result, **new_settings)
            return final_result, final_settings

        combined_validator = lambda *a, **kw: True # Placeholder

        result = GenericTest(
            name=f"{self.name}+{other.name}",
            action=combined_action,
            validator=combined_validator,
        )
        return result


# SIMPLE TESTS


def length_validation_func(result: Confpool, refpool: RefConfpool, **settings) -> bool:
    okay = len(result) == len(refpool)
    if not okay:
        print(f"Length mismatch: actual={len(result)} vs. ref={len(refpool)}")
    return okay
length_validation = ValidationMethod(length_validation_func)

def syms_validation_func(result: Confpool, refpool: RefConfpool, **settings) -> bool:
    actual = result.atom_symbols
    ref = refpool.get_universal_atom_symbols()
    okay = actual == ref
    if not okay:
        print(f"Atom symbols mismatch: actual={actual} vs. ref={ref}")
    return okay
syms_validation = ValidationMethod(syms_validation_func)

def xyzs_validation_func(result: Confpool, refpool: RefConfpool, **settings) -> bool:
    actual_xyzs = [
        m.xyz.tolist()
        for m in result
    ]
    ref_xyzs = [
        [
            xyz.tolist()
            for xyz in xyzs
        ]
        for xyzs in refpool.xyzs
    ]
    okay = match_lists(actual_xyzs, ref_xyzs)
    if not okay:
        print(f"XYZ mismatch: actual={actual_xyzs} vs. ref={ref_xyzs}")
    return okay
xyzs_validation = ValidationMethod(xyzs_validation_func)

def keys_validation_func(result: Confpool, refpool: RefConfpool, **settings) -> bool:
    okay = True
    for keyname, ref_values in refpool.keys.items():
        actual_values = result[keyname]
        cur_okay = match_lists(actual_values, ref_values)
        if not cur_okay:
            print(f"Key mismatch: key='{keyname}' actual={actual_values} vs. ref={ref_values}")
    return okay
keys_validation = ValidationMethod(keys_validation_func)

full_refpool_validation: ValidationMethod = length_validation + syms_validation + xyzs_validation + keys_validation

#
# TEST GENERATORS
#

def create_empty_confpool() -> GenericTest:
    def empty_confpool_action(input, refpool=RefConfpool(), **settings) -> Tuple[Dict, Dict]:
        assert input == {}, f"Got {repr(input)} as input"
        return (Confpool(), {'refpool': refpool, **settings})

    def empty_confpool_validation_func(input, result, refpool, **settings) -> bool:
        return len(result) == len(refpool) and len(result) == 0 and result.is_empty()
    empty_confpool_validation = ValidationMethod(empty_confpool_validation_func)

    empty_confpool = GenericTest(
        name='Create empty confpool',
        action=empty_confpool_action,
        validator=empty_confpool_validation
    )
    return empty_confpool

def load_from_file(filename: str) -> GenericTest:
    def load_action(input, refpool=RefConfpool(), **settings):
        input.include_from_file(filename)
        refpool.load_from_xyz(filename)
        return (input, {'refpool': refpool, **settings})

    load_from_file_test = GenericTest(
        name=f"Load confpool from file '{filename}'",
        action=load_action,
        validator=full_refpool_validation
    )
    return load_from_file_test


def set_key(keyname: str, key_compute: Callable[..., float]) -> GenericTest:
    def set_key_action(input, refpool=None, **settings):
        input[keyname] = key_compute
        if refpool is not None:
            refpool[keyname] = key_compute
            return (input, {'refpool': refpool, **settings})
        return (input, {**settings})

    load_from_file_test = GenericTest(
        name=f"Set key '{keyname}'",
        action=set_key_action,
        validator=full_refpool_validation
    )
    return load_from_file_test


if __name__ == "__main__":
    curdir = os.path.dirname(os.path.realpath(__file__))
    def to_abs(path):
        return os.path.join(curdir, path)
    print("Running tests...")

    main_test = create_empty_confpool() + \
        load_from_file('./crest_conformersA.xyz') + \
        set_key('Energy', lambda m: float(m.descr.strip()))
    
    main_test()
