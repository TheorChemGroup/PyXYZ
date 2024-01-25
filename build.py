import subprocess
import os
import shutil
import glob
import platform
import sys
import copy
import re

NPROC = 6
LIBRARY_NAME = 'pyxyz'
SO_NAME = f'{LIBRARY_NAME}_base'
SHAREDOBJ_MASKS = {
    'Windows': f'{SO_NAME}.cp{{pyver}}*.pyd',
    'Linux': f'{SO_NAME}.cpython-{{pyver}}*.so',
}
assert platform.system() in ['Windows', 'Linux'], f'Running on an unsupported platform ({platform.system()})'
SHAREDOBJ_MASK = SHAREDOBJ_MASKS[platform.system()]
SHAREDOBJ_RELPATH = './build/src'

def is_int(x):
    try:
        int(x)
        return True
    except:
        return False


class FlagParser:
    def __init__(self, argv_flags):
        self.parsed_flags = []
        self.unparsed_flags = [flag for flag in argv_flags if flag.startswith('-')]
        self.all_flags = copy.deepcopy(argv_flags)

        self.ints_assignment = {}
        for i, flag in enumerate(argv_flags):
            if not flag.startswith('-'):
                assert argv_flags[i-1].startswith('-') and is_int(flag), f"Problem with flag {flag}"
                self.ints_assignment[argv_flags[i - 1]] = int(flag)

    def __contains__(self, flag_name):
        assert flag_name not in self.parsed_flags
        res = flag_name in self.unparsed_flags
        if res:
            self.parsed_flags.append(flag_name)
            del self.unparsed_flags[self.unparsed_flags.index(flag_name)]
        return res

    def __getitem__(self, flag_name):
        return self.ints_assignment[flag_name]

    def parsed_all_flags(self):
        return len(self.unparsed_flags) == 0


def runcmd(cmd):
    # Use regular expression to split by spaces while preserving quotes
    parts = [x for x in re.findall(r'(?:[^\s"]*(?:"[^"]*")?)+', cmd) if len(x)> 0]
    subprocess.call(parts)


def build_shared_object(argv_flags):
    flags = []
    # flags.append(f"-DBUILDFLAGS=\"{' '.join(argv_flags)}\"")
    argv_flags = FlagParser(argv_flags)

    # if '-l' in argv_flags:
    #     flags.append("-DUNITTEST=1")
    #     flags.append("-DDEBUG=1")
        
    assert argv_flags.parsed_all_flags()

    runcmd("rm -Rf build/")
    runcmd("mkdir build")

    # runcmd("conan install . --output-folder=build --build=missing --profile=debug")
    runcmd("conan install . --output-folder=build --build=missing")
    
    mainwd = os.getcwd()
    os.chdir(os.path.join(mainwd, "build"))
    # runcmd("cmake .. -DCMAKE_TOOLCHAIN_FILE=conan_toolchain.cmake -DCMAKE_BUILD_TYPE=Debug")
    runcmd(f"cmake .. -DCMAKE_TOOLCHAIN_FILE=conan_toolchain.cmake -DCMAKE_BUILD_TYPE=Release {' '.join(flags)}")
    runcmd(f"cmake --build . -j{NPROC}")
    
    os.chdir(mainwd)
    sofile = glob.glob(os.path.join(SHAREDOBJ_RELPATH, SHAREDOBJ_MASK.format(pyver='')))
    assert len(sofile) == 1
    sofile = sofile[0]

    shutil.copy2(sofile, '.')


if __name__ == "__main__":
    build_shared_object(sys.argv[1:])
