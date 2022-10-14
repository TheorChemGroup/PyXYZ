import os, sys, shutil, subprocess, glob, ntpath

ver = int(sys.argv[1])
setup_lines = open("release_files/setup.py", 'r').readlines()
myversion = None
for i in range(len(setup_lines)):
    if '{ver}' in setup_lines[i]:
        setup_lines[i] = setup_lines[i].format(ver=ver)
        if 'version=' in setup_lines[i]:
            myversion = setup_lines[i].split("'")[1]
setup_text = ''.join(setup_lines)

init_lines = open("release_files/pyxyz/__init__.py", 'r').readlines()
for i in range(len(init_lines)):
    if '{ver}' in init_lines[i]:
        init_lines[i] = init_lines[i].format(ver=repr(myversion))
init_text = ''.join(init_lines)

try:
    shutil.rmtree("build/")
except:
    pass
os.mkdir("build")
mainwd = os.getcwd()
os.chdir("./build")
subprocess.run('cmake ..', shell=True)
subprocess.run('make -j8', shell=True)
os.chdir(mainwd)

print("Creating release directory")
try:
    shutil.rmtree("release/")
except:
    pass
os.mkdir("release")
os.mkdir("release/pyxyz")
sofiles = glob.glob("build/confpool.*.so")
assert len(sofiles) == 1
shutil.copy2(sofiles[0], "release/pyxyz/confpool.so")
for file in glob.glob("release_files/pyxyz/*"):
    if os.path.isfile(file):
        shutil.copy2(file, "release/pyxyz/")
    elif os.path.isdir(file):
        shutil.copytree(file, "release/pyxyz/{}".format(ntpath.basename(file)))
for file in glob.glob("release_files/*"):
    if os.path.isfile(file):
        shutil.copy2(file, "release/")
print("Done creating release directory")

print("Updating setup.py")
with open("release/setup.py", 'w') as f:
    f.write(setup_text)
print("Updating __init__.py")
with open("release/pyxyz/__init__.py", 'w') as f:
    f.write(init_text)
print("Done updating setup.py")
