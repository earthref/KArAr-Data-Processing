#!/usr/bin/env python

"""
NAME
    massspec_karar.py

DESCRIPTION
    Creates a KArAr text file for data model 1.0 from the Mass Spec "Full raw data output" data files. 
    All files in the directory where the program is exicuted will be used to create the KArAr file.

    Crete the MassSpec files from Mass Spec via menu item Analysis/Autoupdate…/Full raw data output.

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

def getVals(value): # get the value and uncertainy from a string with "$name\t$value +- $uncertainty"
    value=value.split('\t')
    value = value[1].split(' ')
    uncertainty = value[2]
    value = value[0]
    return(value,uncertainty)

def make_ISO_datetime(run_date, run_hour):  #From Claude Sonnet 4
    """
    Process run date and hour information into a combined datetime object.

    Args:
        run_date (str): Date in MM/DD/YY format (e.g., "11/29/22")
        run_hour (float): Hour in decimal format (e.g., 17.48333)

    Returns:
        datetime: Combined datetime object
    """
    # Parse the date string
    date_obj = datetime.strptime(run_date, "%m/%d/%Y")

    # Convert decimal hour to hours and minutes
    hours = int(run_hour)
    minutes = int((run_hour - hours) * 60)
    seconds = int(((run_hour - hours) * 60 - minutes) * 60)

    # Combine date and time
    combined_datetime = date_obj.replace(hour=hours, minute=minutes, second=seconds)

    return combined_datetime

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

#   Create contribution table
    cont=pd.DataFrame(columns=['reference', 'funding', 'lab_names', 'supplemental_links', 'description'])
    cont_row={"description":"MassSpec file(s) were used to create this KArAr file."}
    cont.loc[len(cont)] = cont_row

    for file in file_names:
        print("file=",file)
        f=open(file,"r")
        print("file=",file)
#       create file for dataframe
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
    
#       Code to read in other info from MassSpec file here
        
        line=f.readline()
        print("line=",line)
        while "(40Ar/36Ar)atm" not in line:
            print("line=",line)
            line=f.readline()
        ar40_36ar_atmospheric,ar40_36ar_atmospheric_sigma = getVals(line)
        line=f.readline()
        ar38_36ar_atmospheric,ar38_36ar_atmospheric_sigma = getVals(line)
        while "(38Ar/37Ar)Ca" not in line:
            line=f.readline()
        ar38_37ar_calcium,ar38_37ar_calcium_sigma = getVals(line)
        line=f.readline()
        ar38_39ar_potassium,ar38_37ar_potassium_sigma = getVals(line)
        line=f.readline()
        cl36_38cl,cl36_38cl_sigma = getVals(line)
        line=f.readline()
        line=f.readline()
        line=f.readline()
        decay_con_40k_elect,decay_con_40k_elect_sigma = getVals(line)
        line=f.readline()
        decay_con_40k_beta,decay_con_40k_beta_sigma = getVals(line)
        line=f.readline()
        decay_con_37ar,decay_con_37ar_sigma = getVals(line)
        line=f.readline()
        decay_con_39ar,decay_con_39ar_sigma = getVals(line)
        line=f.readline()
        decay_con_36cl,decay_con_36cl_sigma = getVals(line)
        f.close()
    
#       Create the KArAr dataFrames with the headers required by the data model. Other needed columns will be added later

        samp=pd.DataFrame(columns=['sample', 'igsn', 'sample_alternatives', 'location', 'location_alternatives', 'location_type', 'timestamp', 'method_codes', 'setting', 'material', 'material_classification', 'lithology', 'plate_block', 'terrane', 'geological_province_section', 'tectonic_setting', 'formation', 'formation_abbreviation', 'member', 'dir_polarity', 'lat', 'lat_sigma', 'lon', 'lon_sigma', 'geodetic_datum', 'geographic_precision', 'region', 'continent_ocean', 'country', 'state_province', 'village_city', 'sea', 'order', 'height', 'height_sigma', 'elevation', 'core_depth', 'composite_depth', 'description', 'scientists'])

        speci=pd.DataFrame(columns=['specimen', 'igsn', 'specimen_alternatives', 'sample', 'projects', 'material_type', 'material_name', 'material_cleaning', 'grain_size_small', 'grain_size_large', 'irradiated_weight', 'age_calculation_method', 'age', 'age_sigma_analytical', 'age_sigma_internal', 'age_sigma_external', 'age_low', 'age_high', 'age_unit', 'age_experiments', 'age_interpretation', 'age_description', 'stnd_name', 'stnd_citation', 'stnd_material', 'stnd_age', 'stnd_age_sigma', 'stnd_age_unit', 'stnd_40ar_39ar_ratio', 'stnd_40ar_39ar_ratio_sigma', 'stnd_decay_con_40k_tot', 'stnd_decay_con_40k_tot_sigma', 'stnd_decay_con_40k_tot_citation', 'irrad_name', 'irrad_reactor_name', 'irrad_position', 'irrad_description', 'j_value', 'j_value_sigma', 'is_flux_monitor', 'irrad_x', 'irrad_y', 'irrad_z', 'irrad_total_duration', 'irrad_total_end_timestamp', 'irrad_segments', 'decay_con_40k_tot', 'decay_con_40k_tot_sigma', 'decay_con_40k_beta', 'decay_con_40k_beta_sigma', 'decay_con_40k_elect', 'decay_con_40k_elect_sigma', 'decay_con_40k_citation', 'decay_con_39ar', 'decay_con_39ar_sigma', 'decay_con_39ar_citation', 'decay_con_37ar', 'decay_con_37ar_sigma', 'decay_con_37ar_citation', 'decay_con_36cl', 'decay_con_36cl_sigma', 'decay_con_36cl_citation', 'abundance_ratio_40k_k', 'abundance_ratio_40k_k_sigma', 'abundance_ratio_40k_k_citation', 'atomic_weight_k', 'atomic_weight_k_sigma', 'atomic_weight_k_citation', '40ar_36ar_atmospheric', '40ar_36ar_atmospheric_sigma', '40ar_36ar_atmospheric_citation', '38ar_36ar_atmospheric', '38ar_36ar_atmospheric_sigma', '38ar_36ar_atmospheric_citation', '40ar_36ar_cosmogenic', '40ar_36ar_cosmogenic_sigma', '40ar_36ar_cosmogenic_citation', '38ar_36ar_cosmogenic', '38ar_36ar_cosmogenic_sigma', '38ar_36ar_cosmogenic_citation', '39ar_37ar_calcium', '39ar_37ar_calcium_sigma', '39ar_37ar_calcium_citation', '38ar_37ar_calcium', '38ar_37ar_calcium_sigma', '38ar_37ar_calcium_citation', '36ar_37ar_calcium', '36ar_37ar_calcium_sigma', '36ar_37ar_calcium_citation', '40ar_39ar_potassium', '40ar_39ar_potassium_sigma', '40ar_39ar_potassium_citation', '38ar_39ar_potassium', '38ar_39ar_potassium_sigma', '38ar_39ar_potassium_citation', '36ar_38ar_chlorine', '36ar_38ar_chlorine_sigma', '36ar_38ar_chlorine_citation', 'k_ca', 'k_ca_sigma', 'k_ca_citation', 'k_cl', 'k_cl_sigma', 'k_cl_citation', 'ca_cl', 'ca_cl_sigma', 'ca_cl_citation', '36cl_38cl', '36cl_38cl_sigma', '36cl_38cl_citation', 'description', 'instrument_codes', 'software_packages', 'scientists', 'analysts', 'method_codes'])

        exper=pd.DataFrame(columns=['experiment', 'experiment_type', 'extraction_method', 'analysis_batch_location', 'analysis_weight', 'analysis_heating_duration', 'analysis_isolation_duration', 'age_calculation_method', 'age_is_preferred', 'age', 'age_sigma_analytical', 'age_sigma_internal', 'age_sigma_external', 'age_unit', 'age_mswd', 'age_error_magnification', 'age_plateau_width', 'age_n', 'age_steps', 'k_ca_ratio', 'k_ca_ratio_sigma', '40ar_36ar_trapped', '40ar_36ar_trapped_sigma', '40ar_39ar_ratio', '40ar_39ar_ratio_sigma', '40ar_36ar_ratio', '40ar_36ar_ratio_sigma', 'isochron_convergence', 'isochron_iterations', 'description', 'instrument_codes', 'software_packages', 'scientists', 'analysts', 'method_codes'])

        meas=pd.DataFrame(columns=['measurement', 'experiment', 'age', 'age_sigma_analytical', 'age_unit', 'fraction_40ar_radiogenic', 'fraction_39ar_k', 'k_ca_ratio', 'k_ca_ratio_sigma', 'sequence', 'temp', 'temp_unit', 'decay_days', 'intercept_36ar', 'intercept_36ar_sigma', 'intercept_36ar_regression_type', 'intercept_37ar', 'intercept_37ar_sigma', 'intercept_37ar_regression_type', 'intercept_38ar', 'intercept_38ar_sigma', 'intercept_38ar_regression_type', 'intercept_39ar', 'intercept_39ar_sigma', 'intercept_39ar_regression_type', 'intercept_40ar', 'intercept_40ar_sigma', 'intercept_40ar_regression_type', 'intercept_unit', 'blank_36ar', 'blank_36ar_sigma', 'blank_37ar', 'blank_37ar_sigma', 'blank_38ar', 'blank_38ar_sigma', 'blank_39ar', 'blank_39ar_sigma', 'blank_40ar', 'blank_40ar_sigma', 'blank_unit', 'mdf_value', 'mdf_value_sigma', 'mdf_law_applied', 'mdf_40ar_36ar_standard_ratio', 'mdf_40ar_36ar_standard_ratio_sigma', 'total_36ar_39ar_ratio', 'total_36ar_39ar_ratio_sigma', 'total_37ar_39ar_ratio', 'total_37ar_39ar_ratio_sigma', 'total_40ar_39ar_ratio', 'total_40ar_39ar_ratio_sigma', 'corrected_40ar_rad_39ar_k_ratio', 'corrected_40ar_rad_39ar_k_ratio_sigma', 'corrected_39ar_k_36ar_atm_ratio', 'corrected_39ar_k_36ar_atm_ratio_sigma', 'corrected_40ar_rad_atm_36ar_atm_ratio', 'corrected_40ar_rad_atm_36ar_atm_ratio_sigma', 'corrected_39ar_k_40ar_rad_atm_ratio', 'corrected_39ar_k_40ar_rad_atm_ratio_sigma', 'corrected_36ar_atm_40ar_rad_atm_ratio', 'corrected_36ar_atm_40ar_rad_atm_ratio_sigma', 'corr_coefficient_40_36_over_39_36', 'corr_coefficient_36_40_over_39_40', 'corrected_36ar_atmospheric', 'corrected_36ar_atmospheric_sigma', 'corrected_36ar_cosmogenic', 'corrected_36ar_cosmogenic_sigma', 'corrected_36ar_calcium', 'corrected_36ar_calcium_sigma', 'corrected_36ar_chlorine', 'corrected_36ar_chlorine_sigma', 'corrected_37ar_calcium', 'corrected_37ar_calcium_sigma', 'corrected_38ar_atmospheric', 'corrected_38ar_atmospheric_sigma', 'corrected_38ar_cosmogenic', 'corrected_38ar_cosmogenic_sigma', 'corrected_38ar_potassium', 'corrected_38ar_potassium_sigma', 'corrected_38ar_calcium', 'corrected_38ar_calcium_sigma', 'corrected_38ar_chlorine', 'corrected_38ar_chlorine_sigma', 'corrected_39ar_potassium', 'corrected_39ar_potassium_sigma', 'corrected_39ar_calcium', 'corrected_39ar_calcium_sigma', 'corrected_40ar_radiogenic', 'corrected_40ar_radiogenic_sigma', 'corrected_40ar_atmospheric', 'corrected_40ar_atmospheric_sigma', 'corrected_40ar_cosmogenic', 'corrected_40ar_cosmogenic_sigma', 'corrected_40ar_potassium', 'corrected_40ar_potassium_sigma', 'component_unit', 'time_zero']
    )

# Previous column definitions   
#        speci=pd.DataFrame(columns=['specimen', 'igsn', 'specimen_alternatives', 'sample', 'project', 'material', 'mineral_name', 'treatment', 'grain_size_small', 'grain_size_large', 'weight', 'age', 'age_sigma_analytical', 'age_sigma_internal', 'age_sigma_external', 'age_low', 'age_high', 'age_unit', 'age_calculation_method', 'age_interpretation', 'age_is_preferred', 'age_description', 'stnd_name', 'stnd_ref', 'stnd_material', 'stnd_age', 'stnd_age_sigma', 'stnd_age_unit', 'stnd_decay_con_40ar_tot', 'stnd_decay_con_40ar_tot_sigma', 'stnd_decay_con_40ar_beta', 'stnd_decay_con_40ar_beta_sigma', 'stnd_decay_con_40ar_elect', 'stnd_decay_con_40ar_elect_sigma',])

#        meas=pd.DataFrame(columns=['age', 'age_sigma_analytical', 'age_unit', 'fraction_40ar_radiogenic', 'fraction_39ar_k', 'k_ca_ratio', 'k_ca_ratio_sigma', 'sequence', 'standard', 'quality', 'temp', 'temp_unit', 'decay_days', 'intercept_36ar', 'intercept_36ar_sigma', 'intercept_36ar_regression_type', 'intercept_37ar', 'intercept_37ar_sigma', 'intercept_37ar_regression_type', 'intercept_38ar', 'intercept_38ar_sigma', 'intercept_38ar_regression_type', 'intercept_39ar', 'intercept_39ar_sigma', 'intercept_39ar_regression_type', 'intercept_40ar', 'intercept_40ar_sigma', 'intercept_40ar_regression_type', 'intercept_unit', 'blank_36ar', 'blank_36ar_sigma', 'blank_37ar', 'blank_37ar_sigma', 'blank_38ar', 'blank_38ar_sigma', 'blank_39ar', 'blank_39ar_sigma', 'blank_40ar', 'blank_40ar_sigma', 'blank_unit', 'j_value', 'j_value_sigma', 'correction_40ar_36ar_atmospheric', 'correction_40ar_36ar_atmospheric_sigma', 'mdf_value', 'mdf_value_sigma', 'mdf_law_applied', 'mdf_40ar_36ar_standard_ratio', 'mdf_40ar_36ar_standard_ratio_sigma', 'corrected_total_36ar_39ar_ratio', 'corrected_total_36ar_39ar_ratio_sigma', 'corrected_40ar_rad_39ar_k_ratio', 'corrected_40ar_rad_39ar_k_ratio_sigma', 'corrrected_39ar_k_36ar_atm_ratio', 'corrrected_39ar_k_36ar_atm_ratio_sigma', 'corrrected_40ar_rad_atm_36ar_atm_ratio', 'corrected_40ar_rad_atm_36ar_atm_ratio_sigma', 'corrected_39ar_k_40ar_rad_atm_ratio', 'corrected_39ar_k_40ar_rad_atm_ratio_sigma', 'corrected_36ar_atm_40ar_rad_atm_ratio', 'corrected_36ar_atm_40ar_rad_atm_ratio_sigma', 'corr_coefficient_40_36_over_39_36', 'corr_coefficient_36_40_over_39_40', 'corrected_36ar_atmospheric', 'corrected_36ar_atmospheric_sigma', 'corrected_36ar_cosmogenic', 'corrected_36ar_cosmogenic_sigma', 'corrected_36ar_calcium', 'corrected_36ar_calcium_sigma', 'corrected_36ar_chlorine', 'corrected_36ar_chlorine_sigma', 'corrected_37ar_calcium', 'corrected_37ar_calcium_sigma', 'corrected_38ar_atmospheric', 'corrected_38ar_atmospheric_sigma', 'corrected_38ar_cosmogenic', 'corrected_38ar_cosmogenic_sigma', 'corrected_38ar_potassium', 'corrected_38ar_potassium_sigma', 'corrected_38ar_calcium', 'corrected_38ar_calcium_sigma', 'corrected_38ar_chlorine', 'corrected_38ar_chlorine_sigma', 'corrected_39ar_potassium', 'corrected_39ar_potassium_sigma', 'corrected_39ar_calcium', 'corrected_39ar_calcium_sigma', 'corrected_40ar_radiogenic', 'corrected_40ar_radiogenic_sigma', 'corrected_40ar_atmospheric', 'corrected_40ar_atmospheric_sigma', 'corrected_40ar_cosmogenic', 'corrected_40ar_cosmogenic_sigma', 'corrected_40ar_potassium', 'corrected_40ar_potassium_sigma', 'timestamp', 'software_packages']

#
#       In MassSpec file not used - did not find in data model
#        PctAr36Ca, Ar37_Over_Ar39    Ar37_Over_Ar39_Er
        print("meas=",meas)
        

#       Go through the BGC data table row by row and create the KArAr tables
#       index is the Run_ID in the BGC file
        prev_speci_id=""
        for index, row in df.iterrows():
            print("index=",index)
            speci_id=df.loc[index,"Sample"]
            print("speci_id=",speci_id)
            print("prev_speci_id=",prev_speci_id)
            run_id=df.loc[index,"Run_ID"]
            run_id_split=run_id.split('-')
            sequence=run_id.split("-")[1]
            exper_id=run_id.split("-")[0]
            speci_id=df.loc[index,"Sample"] + "-" + exper_id
            samp_id=df.loc[index,"Sample"]
            speci_description = ""
            
            if prev_speci_id != speci_id: # If not a new specimen only add data to measurements table
                exper_row={"experiment": exper_id}
                if "Version" in df.columns:
                    exper_row.update({"software_packages": "MassSpec " + str(df.loc[index, "Version"])})
                else:
                    exper_row.update({"software_packages": "MassSpec"})
               
# for adding to description
#                if df.loc[index,""] != "":
#                    if speci_description = "":
#                        speci_description = speci_description + "MassSpec 'Material' value is " + material_name
#                    else
#                        speci_description = speci_description + ":MassSpec 'Irrad_hole_#' value is " + df.loc[index,"Irrad_hole_#"] 

                if "Material" in df.columns:
                    material_name = df.loc[index,"Material"]
                else:
                    material_name = "Not Specified" 
                if "sanidine" in material_name.lower():
                    material_name = "Sanidine"
                elif "plagioclase" in material_name.lower():
                    material_name = "Plagioclase"
                material_type = material_name
                if "sanidine" in material_type.lower():
                    material_type = "Mineral"
                elif "plagioclase" in material_type.lower():
                    material_type = "Mineral"
                speci_description = speci_description + "MassSpec 'Material' value is " + material_name

                speci_row={
                   "specimen": speci_id, 
                   "igsn": df.loc[index,"IGSN"],
                   "specimen_alternatives": df.loc[index,"Alias"],
                   "sample": samp_id, 
                   "projects": df.loc[index,"Project"],
                   "material_type": material_type,
                   "material_name": material_name,
                   "irradiated_weight": df.loc[index,"Weight"],
                   "instrument_codes": df.loc[index,"System_Name"] + " - " + df.loc[index,"System"],
                   "scientists": df.loc[index,"PrincipalInvestigator"],
                   "description": df.loc[index,"SampleNote"] + ";" + df.loc[index,"Comment"],
                   "ar40_36ar_atmospheric": ar40_36ar_atmospheric,
                   "ar40_36ar_atmospheric_sigma": ar40_36ar_atmospheric_sigma,
                   "ar38_36ar_atmospheric": ar38_36ar_atmospheric,
                   "ar38_36ar_atmospheric_sigma": ar38_36ar_atmospheric_sigma,
                   "ar38_37ar_calcium": ar38_37ar_calcium,
                   "ar38_37ar_calcium_sigma": ar38_37ar_calcium_sigma,
                   "ar38_39ar_potassium": ar38_39ar_potassium,
                   "ar38_37ar_potassium_sigma": ar38_37ar_potassium_sigma,
                   "cl36_38cl": cl36_38cl,
                   "cl36_38cl_sigma": cl36_38cl_sigma,
                   "decay_con_40k_elect": decay_con_40k_elect,
                   "decay_con_40k_elect_sigma": decay_con_40k_elect_sigma,
                   "decay_con_40k_beta": decay_con_40k_beta,
                   "decay_con_40k_beta_sigma": decay_con_40k_beta_sigma,
                   "decay_con_37ar": decay_con_37ar,
                   "decay_con_37ar_sigma": decay_con_37ar_sigma,
                   "decay_con_39ar": decay_con_39ar,
                   "decay_con_39ar_sigma": decay_con_39ar_sigma,
                   "decay_con_36cl": decay_con_36cl,
                   "decay_con_36cl_sigma": decay_con_36cl_sigma,
                   }
                samp_row={
                    "sample": samp_id,
                    "sample_alternatives": df.loc[index,"Alias"],
                    "material": df.loc[index,"Material"],
                    "scientists": df.loc[index,"PrincipalInvestigator"],
                    "location": df.loc[index,"Locality"],
                    "lat": df.loc[index,"Latitude"],
                    "lon": df.loc[index,"Longitude"],
                    "geological_province_section": df.loc[index,"StratPackage"],
                    "formation": df.loc[index,"StratUnit"],
                    "member": df.loc[index,"StratSubUnit"],
                    "height": df.loc[index,"StratHeight"],
                    "lithology": df.loc[index,"Lithology"]
                    }

                # need to confirm these choices
                #    "corrected_36ar_calcium": df.loc[index, "Fract_36Ar_Ca"],
                #    "corrected_37ar_calcium": df.loc[index, "Fract_37Ar_Ca"],
                #    "corrected_38ar_calcium": df.loc[index, "Fract_38Ar_Ca"],

#           add to the measurement table for each data row
            k_to_ca = str(1/float(df.loc[index, "Ca_Over_K"]))
            k_to_ca_sigma = str(1/float(df.loc[index, "Ca_Over_K_Er"]))
            time_zero = make_ISO_datetime(df.loc[index, "Run_Date"],float(df.loc[index, "Run_Hour"]))
            meas_row={
                "measurement": df.loc[index, "Run_ID"],
                "experiment": exper_id,
                "age": df.loc[index, "Age"],
                "age_sigma_analytical": df.loc[index, "Age_Er"],
                "age_unit": "Ma",
                "stnd_age": df.loc[index, "ReferenceAge"],
                "stnd_age_sigma": df.loc[index, "ReferenceAgeEr"],
                "stnd_age_unit": "Ma",
                "stnd_ref": df.loc[index, "ReferenceSource"],
                "fraction_40ar_radiogenic": df.loc[index, "Fract_40Ar_Rad"],
                "fraction_39ar_k": df.loc[index, "Fract_39Ar_K"],
                "k_ca_ratio": k_to_ca,
                "k_ca_ratio_sigma": k_to_ca_sigma,
                "sequence": sequence,
                "time_zero": time_zero,
                "temp": df.loc[index, "Pwr_Achieved"],
                "temp_unit": "Watts",
                "intercept_36ar": df.loc[index, "Ar36_"],
                "intercept_36ar_sigma": df.loc[index, "Ar36_Er"],
                "intercept_37ar": df.loc[index, "Ar37_"],
                "intercept_37ar_sigma": df.loc[index, "Ar37_Er"],
                "intercept_38ar": df.loc[index, "Ar38_"],
                "intercept_38ar_sigma": df.loc[index, "Ar38_Er"],
                "intercept_39ar": df.loc[index, "Ar39_"],
                "intercept_39ar_sigma": df.loc[index, "Ar39_Er"],
                "intercept_40ar": df.loc[index, "Ar40_"],
                "intercept_40ar_sigma": df.loc[index, "Ar40_Er"],
                "intercept_unit": "",
                "blank_36ar": df.loc[index, "Ar36_Bkgd"],
                "blank_36ar_sigma": df.loc[index, "Ar36_BkgdEr"],
                "blank_37ar": df.loc[index, "Ar37_Bkgd"],
                "blank_37ar_sigma": df.loc[index, "Ar37_BkgdEr"],
                "blank_38ar": df.loc[index, "Ar38_Bkgd"],
                "blank_38ar_sigma": df.loc[index, "Ar38_BkgdEr"],
                "blank_39ar": df.loc[index, "Ar39_Bkgd"],
                "blank_39ar_sigma": df.loc[index, "Ar39_BkgdEr"],
                "blank_40ar": df.loc[index, "Ar40_Bkgd"],
                "blank_40ar_sigma": df.loc[index, "Ar40_BkgdEr"],
                "blank_unit": "",
                "irradiation": df.loc[index, "Irrad"],
                "total_36ar_39ar_ratio": df.loc[index, "Ar36_Over_Ar39"],
                "total_36ar_39ar_ratio_sigma": df.loc[index, "Ar36_Over_Ar39_Er"],
                "total_37ar_39ar_ratio": df.loc[index, "Ar37_Over_Ar39"],
                "total_37ar_39ar_ratio_sigma": df.loc[index, "Ar37_Over_Ar39_Er"],
                "total_40ar_39ar_ratio": df.loc[index, "Ar40_Over_Ar39"],
                "total_40ar_39ar_ratio_sigma": df.loc[index, "Ar40_Over_Ar39_Er"],
                "ar36_ar39_corrected": df.loc[index, "Ar36_Over_Ar39"],
                "ar36_ar39_corrected_sigma": df.loc[index, "Ar36_Over_Ar39_Er"]
                }
#                "corrected_36ar_calcium": df.loc[index, "Fract_36Ar_Ca"],
#                "corrected_37ar_calcium": df.loc[index, "Fract_37Ar_Ca"],
#                "corrected_38ar_calcium": df.loc[index, "Fract_38Ar_Ca"],
#                "corrected_39ar_calcium": df.loc[index, "Fract_39Ar_Ca"],
#                "corrected_total_36ar_39ar_ratio": df.loc[index, "Ar36_Over_Ar39"],
#                    "corrected_total_36ar_39ar_ratio_sigma": df.loc[index, "Ar36_Over_Ar39_Er"],
#                    "corrected_40ar_rad_39ar_k_ratio": df.loc[index, ""],
#                    "corrected_40ar_rad_39ar_k_ratio_sigma": df.loc[index, ""],
#                    "corrrected_39ar_k_36ar_atm_ratio": df.loc[index, ""],
#                    "corrrected_39ar_k_36ar_atm_ratio_sigma": df.loc[index, ""],
#                    "corrrected_40ar_rad_atm_36ar_atm_ratio": df.loc[index, ""],
#                    "corrected_40ar_rad_atm_36ar_atm_ratio_sigma": df.loc[index, ""],
#                    "corrected_39ar_k_40ar_rad_atm_ratio": df.loc[index, ""],
#                    "corrected_39ar_k_40ar_rad_atm_ratio_sigma": df.loc[index, ""],
#                    "corrected_36ar_atm_40ar_rad_atm_ratio": df.loc[index, ""],
#                    "corrected_36ar_atm_40ar_rad_atm_ratio_sigma": df.loc[index, ""],
#                    "corr_coefficient_40_36_over_39_36": df.loc[index, ""],
#                    "corr_coefficient_36_40_over_39_40": df.loc[index, ""]

#               Process the "History" column here if needed
            if "Fit_Type" in df.columns:
                fit=df.loc[index,"Fit_Type"]
                print("Fit_Type=",fit)
                i=0
                iso_type=["40","39","38","37","36","39"]
                for char in list(fit):
                    print("char=",char)
                    column_name = "intercept_" + iso_type[i] + "ar_regression_type"
                    if char == "L": 
                        meas_row[column_name] = "Linear"
                    elif char == "P": 
                        meas_row[column_name] = "Parabolic"
                    elif char == "C": 
                        meas_row[column_name] = "Cubic"
                    i+=1

#           XXX need to concat with prevous description from SampleNote - meas.loc[index, "description"]=df.loc[index, "Comment"]
            print("exper_row=",exper_row)
            print("speci=",speci_row)
            print("speci_row=",speci_row)
            print("samp_row=",samp_row)
            print("meas_row=",meas_row)

#           Add the new data to the bottom of the main pandas
            exper.loc[len(exper)] = exper_row
            speci.loc[len(speci)] = speci_row
            samp.loc[len(samp)] = samp_row
            meas.loc[len(meas)] = meas_row

            prev_speci_id=speci_id   # end for loop for lines in file

            meas.loc[len(meas)] = meas_row
            if run_id == "": 
                print("End of step data")
                break 
            #end loop over file text. Loop until step data has ended and breaks the loop

        print("cont=",cont)
        print("exper=",exper)
        print("speci=",speci)
        print("samp=",samp)
        print("meas=",meas)
    
        print("end")

        #end for loop for all files in directory
       
    saveData("contribution.txt","contribution",cont)
    saveData("samples.txt","samples",samp)
    saveData("specimens.txt","specimens",speci)
    saveData("experiments.txt","experiments",exper)
    saveData("measurements.txt","measurements",meas)
    
    makeKArArFile()
#   end file loop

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
#   Irrad_hole_# - a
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
#   Are the columns: Ar36_Over_Ar39    Ar36_Over_Ar39_Er -- etc. corrected?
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
    
