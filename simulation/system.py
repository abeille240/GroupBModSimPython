from os.path import basename, exists

def download(url):
    filename = basename(url)
    if not exists(filename):
        from urllib.request import urlretrieve
        local, _ = urlretrieve(url, filename)
        print('Downloaded ' + local)

download('https://github.com/AllenDowney/ModSimPy/raw/master/modsim.py')

from modsim import *


def make_System():
    system = System(
        students=1500,
        duration=90, #90 minute wait time for students
        prob_fp = 0.25,
        prob_nfp = 0.75
    )
    return system