#!/usr/bin/env python

"""
NAME
    osu_karar_multi.py

DESCRIPTION
    Takes a directory of KArAr .txt files that were created by osu_karar.py (from OSU XML files)
    and combines datasets that have the same DOI.

SYNTAX
    osu_karar_multi.py [command line options]

OPTIONS
    -h  prints the help message and quits

EXAMPLE
    osu_karar_multi.py example.xml
"""

import os
import sys
import shutil

print("start")

if '-h' in sys.argv:
    help(__name__)
    sys.exit()

file_names=os.listdir()
for file_name in file_names:
    f=open(file_name, "r")
    line = f.readline()
    line = f.readline()
    split_line=line.split("\t")
    doi_column=0
    col_num = -1
    print(split_line)
    for column_name in split_line:
        col_num +=1
        if column_name == "citations": doi_column=col_num
        print(column_name)
        print(col_num)
    line = f.readline()
    split_line=line.split("\t")
    doi=split_line[doi_column]
    doi_dir=doi.replace("/","_")
    print(doi_dir)
    if not os.path.exists(doi_dir): os.mkdir(doi_dir)
    new_name=doi_dir + "/" + file_name
    shutil.move(file_name,new_name)
    f.close()
"""
dir_names=os.listdir()
for dir in dir_names:
    print("dir=", dir)
    os.chdir(dir)
    file_names=os.listdir()
    file_list=""
    print("file_names=", file_names)
    for file in file_names:
        file_list=file_list+ " " + file
    if len(file_names) > 1: command="combine_magic.py -F KArArUploadFile.txt -f" + file_list
    print(command)
    os.system(command)
    os.chdir("..")
"""

print("end")
