#!/usr/bin/env python

"""
NAME
    massspec_karar_1.1.py

DESCRIPTION
    Creates a Mass Spec text file for data model 1.1 from the Mass Spec "Full raw data output". 
    Output from Mass Spec via menu item Analysis/Autoupdate…/Full raw data output

SYNTAX
    massspec_karar.py [command line options]

OPTIONS
    -h  prints the help message and quits

EXAMPLE
    osu_karar.py  
"""

import os
import sys
import pandas as pd
#import csv
#import shutil
from datetime import datetime

def addRowToFrame(df,row):
    tmp_df=pd.DataFrame.from_dict(row)
    frames=[df,tmp_df]
    return(pd.concat(frames))

def saveData(file_name,table_name,data_frame):
    file=open(file_name,"w")
    file.write("tab\t" + table_name + "\n")
    file.close()
    data_frame.to_csv(file_name,sep='\t',index=False,mode='a')

def fileParse(samp_table,speci_table,exper_table,meas_table):
    return samp_table,speci_table,exper_table,meas_table
     
def makeKArArFile():
    now = datetime.now()
    now_str= now.isoformat()
    now_str=now_str.replace(":","_")
    sep="sep_12341234zxs"
    f_sep=open(sep,"w")
    f_sep.write(">>>>>>>>>>\n")
    f_sep.close()
    command="cat contribution.txt "+sep+" samples.txt "+sep+" specimens.txt "+sep+" experiments.txt "+sep+" measurements.txt > KArAr_upload_file_"+now_str+".txt"
    os.system(command)
    command="rm contribution.txt samples.txt specimens.txt experiments.txt measurements.txt " + sep
    os.system(command)

def main():
    if '-h' in sys.argv:
        help(__name__)
        sys.exit()
    
    #   Loop over all the files in the directory and convert them to a BGC file
    file_names=os.listdir()
    
    tmp_file="tmp_file.txt"
    print("file_names=", file_names)
    for file in file_names:
        print("file=",file)
        f=open(file,"r")
        tmp=open(tmp_file,"w")
        line=f.readline()
        print("line=",line)
        while line != "\n":
            tmp.write(line)
            line=f.readline()
            print("line=",line)
        tmp.close()
        df=pd.read_csv(tmp_file, sep="\t", dtype=str, na_filter=False, index_col=False)
        print("df.index=",df.index)
        print("df=",df)
        
        os.remove("tmp_file.txt") 
    
    #   Code to read in other info from MassSpec file here
    
        f.close()
    
    # Create the KArAr dataFrames with the headers required by the data model. Other need columns will be added later
    
        meas=pd.DataFrame(columns=['age', 'age_sigma_analytical', 'age_unit', 'fraction_40ar_radiogenic', 'fraction_39ar_k', 'k_ca_ratio', 'k_ca_ratio_sigma', 'sequence', 'standard', 'quality', 'temp', 'temp_unit', 'decay_days', 'intercept_36ar', 'intercept_36ar_sigma', 'intercept_36ar_regression_type', 'intercept_37ar', 'intercept_37ar_sigma', 'intercept_37ar_regression_type', 'intercept_38ar', 'intercept_38ar_sigma', 'intercept_38ar_regression_type', 'intercept_39ar', 'intercept_39ar_sigma', 'intercept_39ar_regression_type', 'intercept_40ar', 'intercept_40ar_sigma', 'intercept_40ar_regression_type', 'intercept_unit', 'blank_36ar', 'blank_36ar_sigma', 'blank_37ar', 'blank_37ar_sigma', 'blank_38ar', 'blank_38ar_sigma', 'blank_39ar', 'blank_39ar_sigma', 'blank_40ar', 'blank_40ar_sigma', 'blank_unit', 'j_value', 'j_value_sigma', 'correction_40ar_36ar_atmospheric', 'correction_40ar_36ar_atmospheric_sigma', 'mdf_value', 'mdf_value_sigma', 'mdf_law_applied', 'mdf_40ar_36ar_standard_ratio', 'mdf_40ar_36ar_standard_ratio_sigma', 'corrected_total_36ar_39ar_ratio', 'corrected_total_36ar_39ar_ratio_sigma', 'corrected_40ar_rad_39ar_k_ratio', 'corrected_40ar_rad_39ar_k_ratio_sigma', 'corrrected_39ar_k_36ar_atm_ratio', 'corrrected_39ar_k_36ar_atm_ratio_sigma', 'corrrected_40ar_rad_atm_36ar_atm_ratio', 'corrected_40ar_rad_atm_36ar_atm_ratio_sigma', 'corrected_39ar_k_40ar_rad_atm_ratio', 'corrected_39ar_k_40ar_rad_atm_ratio_sigma', 'corrected_36ar_atm_40ar_rad_atm_ratio', 'corrected_36ar_atm_40ar_rad_atm_ratio_sigma', 'corr_coefficient_40_36_over_39_36', 'corr_coefficient_36_40_over_39_40', 'corrected_36ar_atmospheric', 'corrected_36ar_atmospheric_sigma', 'corrected_36ar_cosmogenic', 'corrected_36ar_cosmogenic_sigma', 'corrected_36ar_calcium', 'corrected_36ar_calcium_sigma', 'corrected_36ar_chlorine', 'corrected_36ar_chlorine_sigma', 'corrected_37ar_calcium', 'corrected_37ar_calcium_sigma', 'corrected_38ar_atmospheric', 'corrected_38ar_atmospheric_sigma', 'corrected_38ar_cosmogenic', 'corrected_38ar_cosmogenic_sigma', 'corrected_38ar_potassium', 'corrected_38ar_potassium_sigma', 'corrected_38ar_calcium', 'corrected_38ar_calcium_sigma', 'corrected_38ar_chlorine', 'corrected_38ar_chlorine_sigma', 'corrected_39ar_potassium', 'corrected_39ar_potassium_sigma', 'corrected_39ar_calcium', 'corrected_39ar_calcium_sigma', 'corrected_40ar_radiogenic', 'corrected_40ar_radiogenic_sigma', 'corrected_40ar_atmospheric', 'corrected_40ar_atmospheric_sigma', 'corrected_40ar_cosmogenic', 'corrected_40ar_cosmogenic_sigma', 'corrected_40ar_potassium', 'corrected_40ar_potassium_sigma', 'timestamp', 'software_packages']
    )
        exper=pd.DataFrame(columns=['experiment', 'age_calculation_method'])
        speci=pd.DataFrame(columns=['specimen', 'igsn', 'specimen_alternatives', 'sample', 'project', 'material', 'mineral_name', 'treatment', 'grain_size_small', 'grain_size_large', 'weight', 'age', 'age_sigma_analytical', 'age_sigma_internal', 'age_sigma_external', 'age_low', 'age_high', 'age_unit', 'age_calculation_method', 'age_interpretation', 'age_is_preferred', 'age_description', 'stnd_name', 'stnd_ref', 'stnd_material', 'stnd_age', 'stnd_age_sigma', 'stnd_age_unit', 'stnd_decay_con_40ar_tot', 'stnd_decay_con_40ar_tot_sigma', 'stnd_decay_con_40ar_beta', 'stnd_decay_con_40ar_beta_sigma', 'stnd_decay_con_40ar_elect', 'stnd_decay_con_40ar_elect_sigma',])
        samp=pd.DataFrame(columns=['sample', 'igsn', 'method_codes',])
        cont=pd.DataFrame(columns=["description"])
    
        cont_row={"description": "MassSpec file(s) were used to create this KArAr file."}
        cont.loc[len(cont)] = cont_row
    
        meas["measurement"]=df["Run_ID"]
        meas["specimen"]=df["Sample"]
        meas["stnd_age"]=df["ReferenceAge"]
        meas["stnd_age_sigma"]=df["ReferenceAgeEr"]
        meas["stnd_ref"]=df["ReferenceSource"]
        meas["irradiation"]=df["Irrad"]
        meas["ar36_ar39_corrected"]=df["Ar36_Over_Ar39"]
        meas["ar36_ar39_corrected_sigma"]=df["Ar36_Over_Ar39_Er"]
        # need to confirm these choices
        meas["corrected_36ar_calcium"]=df["Fract_36Ar_Ca"]
        meas["corrected_37ar_calcium"]=df["Fract_37Ar_Ca"]
        meas["corrected_38ar_calcium"]=df["Fract_38Ar_Ca"]
        meas["corrected_39ar_calcium"]=df["Fract_39Ar_Ca"]
        #isotopic ratios
        meas["corrected_total_36ar_39ar_ratio"]=df["Ar36_Over_Ar39"]
        meas["corrected_total_36ar_39ar_ratio_sigma"]=df["Ar36_Over_Ar39_Er"]
#        meas["corrected_40ar_rad_39ar_k_ratio"]=df[""]
#        meas["corrected_40ar_rad_39ar_k_ratio_sigma"]=df[""]
#        meas["corrrected_39ar_k_36ar_atm_ratio"]=df[""]
#        meas["corrrected_39ar_k_36ar_atm_ratio_sigma"]=df[""]
#        meas["corrrected_40ar_rad_atm_36ar_atm_ratio"]=df[""]
#        meas["corrected_40ar_rad_atm_36ar_atm_ratio_sigma"]=df[""]
#        meas["corrected_39ar_k_40ar_rad_atm_ratio"]=df[""]
#        meas["corrected_39ar_k_40ar_rad_atm_ratio_sigma"]=df[""]
#        meas["corrected_36ar_atm_40ar_rad_atm_ratio"]=df[""]
#        meas["corrected_36ar_atm_40ar_rad_atm_ratio_sigma"]=df[""]
#        meas["corr_coefficient_40_36_over_39_36"]=df[""]
#        meas["corr_coefficient_36_40_over_39_40"]=df[""]
#
#       In MassSpec file not used - did not find in data model
#        PctAr36Ca, Ar37_Over_Ar39	Ar37_Over_Ar39_Er
        print("meas=",meas)
        
    #   Go through the BGC data table row by row and create the KArAr tables
    #   index is the Run_ID in the BGC file
        prev_speci_name=""
        for index, row in df.iterrows():
            print("index=",index)
            speci_name=df.loc[index,"Sample"]
            print("speci_name=",speci_name)
            print("prev_speci_name=",prev_speci_name)
            if prev_speci_name != speci_name:
                run_id=df.loc[index,"Run_ID"]
                exper_id=run_id.split("-")[0]
                exper_row={"experiment": exper_id}
                exper_row.update({"software": "MassSpec " + str(df.loc[index,"Version"])})
                speci_row={
                   "specimen": df.loc[index,"Sample"],
                   "specimen_alternative": df.loc[index,"Alias"],
                   "material": df.loc[index,"Material"],
                   "project": df.loc[index,"Project"],
                   "igsn": df.loc[index,"IGSN"],
                   "instrument_codes": df.loc[index,"System_Name"] + " - " + df.loc[index,"System"],
                   "specimen": df.loc[index,"Sample"],
                   "specimen_alternative": df.loc[index,"Alias"],
                   "material": df.loc[index,"Material"],
                   "scientists": df.loc[index,"PrincipalInvestigator"],
                   "project": df.loc[index,"Project"],
                   "igsn": df.loc[index,"IGSN"],
                   "description": df.loc[index,"SampleNote"] + ";" + df.loc[index,"Comment"],
                   "instrument_codes": df.loc[index,"System_Name"] + " - " + df.loc[index,"System"],
                   "weight": df.loc[index,"Weight"],
                   }
                samp_row={
                    "sample": df.loc[index,"Sample"],
                    "sample_alternative": df.loc[index,"Alias"],
                    "material": df.loc[index,"Material"],
                    "scientists": df.loc[index,"PrincipalInvestigator"],
                    "location": df.loc[index,"Locality"],
                    "lat": df.loc[index,"Latitude"],
                    "lon": df.loc[index,"Longitude"],
                    "geological_province_sections": df.loc[index,"StratPackage"],
                    "formation": df.loc[index,"StratUnit"],
                    "member": df.loc[index,"StratSubUnit"],
                    "height": df.loc[index,"StratHeight"],
                    "lithologies": df.loc[index,"Lithology"]
                    }
    #        XXX need to concat with prevous description from SampleNote - meas.loc[index, "description"]=df.loc[index, "Comment"]
                print("exper_row=",exper_row)
                print("speci_row=",speci_row)
                print("samp_row=",samp_row)
                exper=pd.concat([exper, pd.DataFrame([exper_row])], ignore_index=True)
                speci=pd.concat([speci, pd.DataFrame([speci_row])], ignore_index=True)
                samp=pd.concat([samp, pd.DataFrame([samp_row])], ignore_index=True)
                # end if for grouping experiments
           
    #       Process the "History" column here if needed
    
    #       hist=df.loc[index, "History"]
    #       hist_list=hist.split(";")
                
            fit=df.loc[index,"Fit_Type"]
            print("Fit_Type=",fit)
            i=0
            iso_type=["40","39","38","37","36","39"]
            for char in list(fit):
                print("char=",char)
                column_name = "intercept_" + iso_type[i] + "ar_regression_type"
                if char == "L": 
                    meas.loc[index, column_name] =  "Linear"
                elif char == "P": 
                    meas.loc[index, column_name] =  "Parabolic"
                elif char == "C": 
                    meas.loc[index, column_name] =  "Cubic"
                i+=1
                print("i=",i)
            prev_speci_name=speci_name   # end for loop
    
        print("cont=",exper)
        print("exper=",exper)
        print("speci=",speci)
        print("samp=",samp)
        print("meas=",samp)
       
    saveData("contribution.txt","contribution",cont)
    saveData("samples.txt","samples",samp)
    saveData("specimens.txt","specimens",speci)
    saveData("experiments.txt","experiments",exper)
    saveData("measurements.txt","measurements",meas)
    
    makeKArArFile()

if __name__ == "__main__":
    main()

#   Notes

#   data model columns Not in MassSpec raw data file
#   samp.location_alternatives
#   samp.location_type
#   samp.lat_sigma
#   samp.lon_sigma
#   samp.dir_polarity

#   In MassSpec but not in data model
#   Irrad_hole_#
#   StratHeightEr 
#   ChemType (don't know meaning)
#   Status, Status_Note, Status_Note_Index, File, File (two File columns)
#   

#   Maybe add to MassSpec
#   instrument_code  - for now combine System_Name and System

#   values that will be in two tables in karar
#   spc.software_package - exp.software_package
#   spc.software_package - m.software_package

#   Unknown MassSpec columns 
#   ChemType
#   System
#   Irrad_Package
#   System - "Internal BGC instrument label?"
#   Irrad_Package - "Name of the whole disk stack?"

#   Not used MassSpec columns
#   Irrad_Package, Irrad_Level, Run_Date, Run_Hour, Run_SecSince1904, Status, Status_Note, Status_Note_Index, File, File, Version, DB_AnalysisID, DB_LoginSessionID, Original import ID, History(may use), Signal_Norm., Fract_Deliv_To_MS, Run Script, 

#   Other
#   Get regression type from Fit_Type
#   MassSpec IGSN set to specimen not sample

#   Questions for Al
#   What does Ar39-1 record as there is also a Ar39
#   What is Status?
#   What is ChemType?
#   Are the 6 fit types in order Ar40_ Ar39-1_ Ar38_ Ar37_ Ar36_ Ar39_
#   Is there a "C" for cubic fits? 
#   --Above asked already----   
#   Are the columns: Ar36_Over_Ar39	Ar36_Over_Ar39_Er -- etc. corrected?
#   Does Age_Er_with_external_error include J error?
#   Are age units in Ma

#   Questions for Anthony
#   Should we change the name from "standard" to "reference"?
#   Correlation Coefficient ⁴⁰Ar ³⁶Ar Over ³⁹Ar ³⁶Ar
#   Correlation Coefficient ³⁶Ar⁴⁰Ar Over ³⁹Ar⁴⁰Ar
#   We have instrument codes at the measurement and specimen levels. I moved the measurement level to the experiment level becaue an experiment should all be done with one instrument.
#   
#   
#   Todo
#   grab timestamp from History
#   "Linear" and "Parabolic" for Regression Type controlled vocab
#   Do we just have irradiation position? we are already doing Height (z) so what about x and y
#     instead of j correction tables. We should do it this way. 
    
