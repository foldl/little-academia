import sys, os

this_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
PATH_APP = this_dir
PATH_BINDS = this_dir
PATH_SCRIPTS = this_dir
sys.path.append(PATH_BINDS)