#!/usr/bin/env python

"""
NAME
    sort_osu.py

DESCRIPTION
    Places OSU XML files in subdirectories based on the reference the files go with.

SYNTAX
    sort_osu.py [command line options]

OPTIONS
    -h  prints the help message and quits


EXAMPLE
    Command line for the example dataset:
    osu_karar.py example.xml 
"""

import os
import sys
import csv
import shutil
import pandas as pd
from datetime import datetime

print("start")

if '-h' in sys.argv:
    help(__name__)
    sys.exit()

# move files with the same ref doi to the same dir for combining

file_names=os.listdir()
if ".DS_Store" in file_names: file_names.remove(".DS_Store") #remove Mac OS extra file
print(file_names)
for file_name in file_names:
    doi=""
    f=open(file_name, "r")
    line = f.readline()
    line = f.readline()
    line = f.readline()
    splitline = line.split('" ')
    for value in splitline:
        if "preferredAgeReference=" in value:
            value=value.split('"')
            doi=value[1].split("doi: ")
            doi=doi[-1]
            if " issn: " in doi:
                doi=doi.split(" ")
                doi=doi[0]
            if doi.endswith("."): doi=doi[:-1] #remove osu xml errant "." at the end of doi
            doi=doi.strip()
            print("doi=",doi)
            break
    doi_dir=doi.replace("/","_")
    print(doi_dir)
    if not os.path.exists(doi_dir): os.mkdir(doi_dir)
    new_name=doi_dir + "/" + file_name
    shutil.move(file_name,new_name)
    f.close()
 
print("end")
