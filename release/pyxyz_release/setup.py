import platform, glob, shutil, os, json
from setuptools import setup

LIBRARY_NAME = 'pyxyz'
SO_NAME = f'{LIBRARY_NAME}_base'

# OS specifics
CUR_OS = platform.system()
SHAREDOBJ_TEMPLATE = {
    'Windows': f'{SO_NAME}.cp{{py_ver}}-win_amd64.pyd',
    'Linux': f'{SO_NAME}.cpython-{{py_ver}}*-x86_64-linux-gnu.so',
}
SO_FINAL_NAMES = {
    'Linux': f'{SO_NAME}.so',
    'Windows': f'{SO_NAME}.pyd',
}
SO_FINAL_NAME = SO_FINAL_NAMES[CUR_OS]
assert CUR_OS in ['Linux', 'Windows'], "Only Linux and Windows platforms are supported"
if CUR_OS == 'Windows':
    DLLDEPS_JSON = 'win_dlldeps.json'
    DLL_STORAGE_DIR = 'win_dlls'

# Python version specifics
python_version_tuple = platform.python_version_tuple()
py_ver = int(f"{python_version_tuple[0]}{python_version_tuple[1]}")

RELEASE_DIR = LIBRARY_NAME
INSTALL_ADDITIONAL_FILES = []

# ===============================
# Actual installation starts here
# ===============================
# Find the appripriate build of vf3py shared library
so_list = glob.glob(SHAREDOBJ_TEMPLATE[CUR_OS].format(py_ver=py_ver))
assert len(so_list) < 2, "Several pre-built libraries were found for your python version. This shouldn't have happend"
assert len(so_list) == 1, "There is no pre-built library for your version of Python"\
                                f"(your={python_version_tuple[0]}.{python_version_tuple[1]}), "\
                                "supported={3.7, ..., 3.11} (Linux) / {3.8, ..., 3.11} (Windows)"
object_name = so_list[0]

# Remove the library copied earlier if exists
so_final_path = os.path.join(RELEASE_DIR, SO_FINAL_NAME)
if os.path.exists(so_final_path):
    os.remove(so_final_path)
# Put the build of ringo shared library into the package
shutil.copy2(object_name, so_final_path)

# Copy all DLLs required for running in Windows
if CUR_OS == 'Windows':
    assert os.path.isfile(DLLDEPS_JSON), f'Required file "{DLLDEPS_JSON}" not found'
    with open(DLLDEPS_JSON, 'r') as f:
        dlldeps_data = json.load(f)
    assert object_name in dlldeps_data, f"'{object_name}' is not accounted in {DLLDEPS_JSON}"
    for file in dlldeps_data[object_name]:
        shutil.copy2(os.path.join(DLL_STORAGE_DIR, file), RELEASE_DIR)
        INSTALL_ADDITIONAL_FILES.append(file)


setup(
    name=LIBRARY_NAME,
    version='0.0.1',
    author='Nikolai Krivoshchapov',
    python_requires=f'=={python_version_tuple[0]}.{python_version_tuple[1]}.*',
    install_requires=[
        'numpy',
        'networkx',
    ],
    packages=[LIBRARY_NAME],
    package_data={RELEASE_DIR: [
        # The core of Pyxyz
        '__init__.py',
        SO_FINAL_NAME,
        'cpppart/cpppart.py',

        # Python backend to be called from C++ only
        'moltopology/__init__.py',
        'moltopology/moltopology.py',

        # Utilities
        'molgraph.py',
        'utils.py',

        # Testing
        'test/__init__.py',
        'test/*.xyz',
    ] + INSTALL_ADDITIONAL_FILES}
)
