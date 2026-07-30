import sys
import logging
import json
import re
import traceback
from fuzzywuzzy import fuzz, process
import difflib

document_list = ['Accident Report Form' , 'Field Assembly Manual' , 'General Document' , 'Marketing General Document' , 
'Marketing Model Specific  Document' , 'Operation and Maintenance Manual' , 'Parts Book' , 'Parts Book PDF' ,'Parts Public Document' , 
'Parts Subsidiary Document' , 'Safety Training Material' , 'Service Komatsu Document' , 
'Service Private Document' , 'Service Public Document' , 'Shop Manual' , 'Training Public Document' , 
'Parts Private Document' , 'Marketing News' , 'Price Lists' , 'Sales Brochuers' , 'Financial Bulletins' , 
'Price And Policy Letters' , 'PSN Documents' , 'Quick Reference Sheet' , 'Forestry Products' , 'Sales Marketing' , 'Marketing Sales' , 
'KAC Service Public Document' , 'Training Public Document' , 'KUC Procedure Manual Edition' , 
'Machine and Engine Model Reference Table' , 'Welding I' , 'Welding II' , 'KAC Marketing General Document' , 
'Sales Brochure' , 'KAC Service Private Document' , 'KAC Telematics' , 'KAC Forklift','Electrical Manual','Mechanical Manual','Operator\'s Manual','Technology and Software Manual']

product_list = ['Rigid Dump Trucks' , 'Mobile Crushers and Recyclers' , 'Bulldozers' , 'Wheel Dozers' , 'Crawler Excavators' , 
                'Wheel Loaders' , 'Articulated Dump Trucks' , 'Trash Compactors And Loaders' , 'Motor Graders ',
                'Attachments' , 'Engines' , 'Rollers' , 'Telescopic Handlers' , 'Others' , 'Forklifts' , 'Backhoe Loaders' , 
                'Wheeled Excavators' , 'Skid Steer Loaders' , 'Crawler Carriers' , 'Engine Generator Sets' , 'Mobile Cranes' , 
                'Hydraulic Mining Shovels' , 'Slag Dump Trucks' , 'Wheel Stabilizer ',  'Crawler Dozers' , 'Forestry' , 
                'Special Application Machines' , 'Motor Scrapers' , 'Towing Tractors' , 'Crawler Loaders' , 'Crawler Stabilizer' , 
                'Road Cutter' , 'Hydraulic Breaker' , 'Crawler Feller Harvesters' , 'Crawler Feller Bunchers' , 'Hydraulic Excavators' , 
                'Felling Heads (Forestry)' , 'Forwarders (Forestry)' , 'Harvesting Heads (Forestry)' , 
                'Log Loaders / Forestry Excavators (Forestry)' , 'Wheeled Harvesters (Forestry)' , 'Tracked Feller Bunchers (Forestry)' , 'GENERAL INFORMATION' , 
                'AIR CONDITIONER MANUAL' , 'Tracked Harvesters (Forestry)' , 'CE - Articulated Dump Trucks' , 'CE - Crawler Dozers' , 
                'CE - General Information' , 'CE - Hydraulic Excavators' , 'CE - Motor Graders' , 'CE - Rigid Dump Trucks' , 'CE - Wheel Loaders' , 
                'Battery Forklift Counter Balance Type' , 'Gasoline Engine Forklift' , 'Diesel Engine Forklift' , 
                'Battery Forklift Reach Type' , 'Shovel Loader' , 'Mining','Drills/ Pile Drivers','Electric Rope Shovels','Hybrid Shovels']

type1_documents = ['Shop Manual', 'Sales Catalog / Spec Sheets', 'PSN Documents','Price Lists', 'Price And Policy Letters',
                     'Parts Book','Parts Book PDF' ,'Operation and Maintenance Manual', 'Forestry Products', 'Field Assembly Manual','Electrical Manual','Mechanical Manual','Operator\'s Manual','Technology and Software Manual']
type1_products = ['Wheel Loaders', 'Hydraulic Mining Shovels',   'Battery Forklift-Counter-Balance Type',
       'Battery Forklift-Reach Type', 'Gasoline Engine Forklift', 'Diesel Engine Forklift', 'Shovel Loader', 'Rigid Dump Trucks',
       'Air Conditioner Manual', 'Hydraulic Excavators', 'Crawler Dozers', 'Mining Shovels', 'Articulated Dump Trucks',
       'Mobile Crushers And Recyclers', 'Motor Graders ', 'Engines','Crawler Excavators', 'Bulldozers', 'Wheel Dozers', 'Forklifts',
       'Telescopic Handlers', 'Trash Compactors And Loaders', 'Wheeled Excavators', 'Backhoe Loaders', 'Attachments',
       'Skid Steer Loaders', 'Crawler Carriers', 'Others', 'Rollers','Engine Generator Sets', 'Mobile Cranes', 'Slag Dump Trucks',
       'Wheel Stabilizer ', 'Mining', 'CE - Wheel Loaders','Wheeled Harvesters (Forestry)', 'Tracked Feller Bunchers (Forestry)',
       'Tracked Harvesters (Forestry)', 'CE - Hydraulic Excavators', 'CE - Crawler Dozers', 'Harvesting Heads (Forestry)',
       'Forwarders (Forestry)', 'Utility Division Price Lists','CE - Rigid Dump Trucks', 'CE - Articulated Dump Trucks',
       'CE - Motor Graders','Log Loaders / Forestry Excavators (Forestry)', 'Felling Heads (Forestry)', 
       'CE - General Information', 'Forestry', 'Crawler Stabilizer', 'Motor Scrapers','Drills/ Pile Drivers','Electric Rope Shovels','Hybrid Shovels']

type2_category1 = ['Finance', 'Komatsu Financial', 'Other Documents(CSS Miscellaneous)', 'Parts Operation',
       'Price And Policy Letters', 'Price Lists', 'Sales & Marketing', 'Sales Literature', 'Service Operation', 'Telematics', 'Training','Brand Management']

type2_category2 = ['Product Type', 'Bulletins/PPL', 'Flyers', 'Communications','Price and Policy letters & Bulletins', 'Flyers/Ads',
       'Salesman summaries', 'Documents and Forms', 'KF Communications', 'MAF Drift Test', 'AIR CONDITIONER MANUAL',
       'Component Repair Manual', 'Crane Load Ratings', 'Forklift','Parts - Management & Operation', 'Flash News', 'Sales Material',
       'Safety Critical Parts', 'Guidance for Reusable Parts', 'Inspection Sheet', 'Forestry Division Price and Policy Letters',
       'Mining Division Price and Policy Letters', 'Utility Division Price and Policy Letters',  'CE -  Subject 7 Pricing Procedures',
       'CE -  Subject 8 Price Announcements - New Models', 'CE - Subject 9 Price Announcements - Product Price Changes or Additions',
       'CE - Subject 10 Freight and Handling Charges-Miscellaneous', 'CE - Subject 11 Consignment','CE - Subject 2 Sales and Service Agreement',
       'CE - Subject 3 Wholesale Discounts and Terms', 'CE - Subject 5 Price Protection and Price Guarantee', 'CE - Subject 6 Product Service Policies',
       'CE - Subject 1 Price and Policy Letter and Machine Price List Distribution', 'Forestry-Komatsu', 'Competitive Information', 'KOMTRAX Material',
       'Product Bulletins', 'Product News', 'Promotional Goods', 'Sales Presentations', 'Sales Guides', 'Sales Brochures',
       'Marketing Bulletins', 'Sales Presentation Kits', 'Outlet Clearance Guides', 'Forms', 'Brochures', 'KTIP - Tip of the week', 'Bid Specs', 
       'Posters', 'Marketing News','Competitive Info', 'Mining Division Application Studies', 'KOWA','Portuguese Spec Sheets', 'ReMarketing', 'DVDs', 'Videos', 'Sales Literature Listing', 'SEST Training Presentation',
       'Spec and Application Handbook', 'Tier 4 Final Engine Demonstration', 'KOMTRAX and VHMS','Komatsu Logotype Manual', 'Product Guides', 'Product Training', 'Quick Reference', 'Compact Comparison Guide', 'Walkarounds',
       'Lift Charts', 'Available Inventory',  'Forklifts - Latin America Only', 'iMC Posters','iMC Product Bulletins', 'Spec Files', 'Application Engineering - Marketing News', 'Forestry Machines',
       'Safety', 'Service Policy & Management', 'Machine and Engine Model Reference Table', 'Training Manual ', 'Service Policy and Procedure Manual', 'Reman', 'Procedure for Set/Change/Cancel ', 'Pay Load Meter',
       'Suspension Rebuild ', 'Welding Manuals','Technical Support forms', 'Service Tool and Facility','Fuel Injection Pump Calibration Data', 'Service ICT System', 'Service Operation Kaizen', 'Service Program', 'Contract Business',
       'KOMTRAX', 'PLM', 'Komtrax Plus', 'TPK', 'Training Aid', 'User Text', 'Training Materials Releases', 'Cartersville Product Training']


model_expressions = [r'^PC\d{2,}', r'^BM\d{2,}' ,r'^BR\d{2,}',r'^HM\d{2,}', r'^HB\d{2,}' , r'^WA\d{2,}','^\d{1}\D{1}\d{2}(\D|$)'
                     , '(^|\D)\d{2,3}(\D|$)','KVX' , r'^BZ\d{2,}' , r'\b^[A-Za-z]{1}\w{1,}-\w{1,3}\b'
                     , r'\b[A-Z]{1}\d{1,2}[A-Z]{1}\b', '^\D{2}\d{2}(\D|$)', '^\D{2}\d{4}(\D)',r'^EG\d{2,}']

serial_expressions = [r'^[A-Z]{0,3}\d{4,}' , '\bUP\b' , r'\d{6,}' , r'^SN\d{2,}' , r'^S/N\d{2,}' , r'^S#\d{2,}' , r'^#\d{2,}' , r'^SN#\d{2,}']

serial_joins = ['to' , 'between']

noise_list = ['and' , 'is' , 'for' , 'get' , ',' , ':' , ';']

remove_list = ['/' , '-' ]

document_acro = ['OMM', 'PB', 'SM', 'FAM', 'GRP', 'OPM', 'PBS', 'QRS', 'FP', 'SMG', 'STCM', 'UT', 'UIM', 'TA','QRG','OES','EM','MM','OM','TSM']
document_full = ['Operation and Maintenance Manual', 'Parts Book', 'Shop Manual', 'Field Assembly Manual', 
'Guidance for Reusable Parts', 'Operation and Parts Manual', 'Parts Book Supplement', 'Quick Reference Sheet', 
'Facilities Planning', 'Service Management Guide', 'Service Training Course Material', 'User Text', 
'Unit Instruction Manual', 'Training Aid', 'Quick Reference Sheet','Service Public Document','OES Form','Electrical Manual','Mechanical Manual','Operator\'s Manual','Technology and Software Manual']
product_acro = ['CE', 'MCR', 'ADT', 'BL', 'CC', 'CL', 'CS', 'EGS', 'MC', 'MG', 'MS', 'RDT', 'SSL', 'SDT', 
'SAM' , 'TH' , 'TT' , 'TCL' , 'WD' , 'WL' , 'WS' , 'WE', 'Shovel', 'PC', 'HM', 'CD', 'GD' , 'HD', 'WA' , 'PW','DPD','ERS','HS']
product_full = ['Crawler Excavators' , 'Mobile Crushers And Recyclers' , 'Articulated Dump Trucks'  , 
'Backhoe Loaders' ,  'Crawler Carriers' , 'Crawler Loaders' , 'Crawler Stabilizer' , 'Engine Generator Sets' 
 , 'Mobile Cranes' , 'Motor Graders' , 'Motor Scrapers' ,  'Rigid Dump Trucks' , 'Skid Steer Loaders' , 
 'Slag Dump Trucks' , 'Special Application Machines' , 'Telescopic Handlers' , 'Towing Tractors' , 
 'Trash Compactors And Loaders' , 'Wheel Dozers' , 'Wheel Loaders' , 'Wheel Stabilizer' , 'Wheeled Excavators', 'Crawler Excavators' ,'Crawler Excavators' ,
'Articulated Dump Trucks'  , 'Crawler Carriers' ,'Motor Graders' , 'Rigid Dump Trucks' ,'Wheel Loaders' , 'Wheeled Excavators','Drills/ Pile Drivers','Electric Rope Shovels','Hybrid Shovels']

languages = ['JPN' , 'THA' , 'RUS' , 'IDN' , 'CHN' , 'USA', 'PHL','China','Thailand','Indonesia' , 'America' , 'Russia', 'Philippines','BRA','Brazil','DEU','Germany','Japan'
            'GBR','Britain','United Kingdom','UK', 'IND','India','ITA','Italy','SGP','Singapore']
country_abbs = ['jpn' , 'tha' , 'rus' , 'idn' , 'chn' , 'usa', 'phl','bra','deu','gbr','uk', 'ind','ita','sgp']

serial_range_list = ['from','ranging','starting','start','beginning']

def generate_capitals(word_list):
    acro_list = []
    fullword_list = []
    for document in word_list:
        words = [word.lower() for word in document.split() if word.lower() not in noise_list]
        if len(words) >= 2:
            acro_word = ''.join(w[0].upper() for w in words)
            acro_list.append(acro_word)
            fullword_list.append(document)
    return acro_list , fullword_list

def search_partial_matches(text_list , word_list , split_list):
    list_of_partials = []
    filtered_words = [word.lower() for word in text_list if word.isalpha() == True and len(word) >= 3 ]
    print(f"filtered_words : {filtered_words}")
    listed_words = []
    for word in filtered_words:
        if any(word in splitword for splitword in split_list):
            listed_words.append(word)
    print(f"listed_words : {listed_words}")
    for document in word_list:
        document_words = [word.lower() for word in document.split() if word.lower() not in noise_list]
        matched_words = [word for word in listed_words if any(word in splitword for splitword in document_words)]
        if len(matched_words) > 0:
            print(document)
            print(f"matched_words : {matched_words}")
        if (((len(set(listed_words)) - len(set(matched_words))) == 0 ) and len(listed_words) == 2):
                list_of_partials.append(document)
        elif (((len(set(listed_words)) - len(set(matched_words))) <= 1 ) and len(set(listed_words)) > 0 and len(set(matched_words)) > 0):
                list_of_partials.append(document)
    return list_of_partials


def split_words_from_list(word_list , noise_list):
    split_word_list = []
    for word in word_list:
        for single_word in word.split():
            if single_word.lower() not in noise_list:
                split_word_list.append(single_word.lower())
    split_word_list = list(set(split_word_list))
    return split_word_list

def catch_exception_log(e):
    logging.error('Error Return Type: %s', type(e))
    logging.error('Error Class: %s', e[0])
    logging.error('Error Message: %s', e[1])
    logging.error('Error Traceback: %s', traceback.format_tb(e[2]))

def get_model_parts(model_expressions):
    model_parts = []
    try:
        for exp in model_expressions:
            model_parts.append(re.sub('[^A-Z]', '', exp))
    except Exception as e:
        e = sys.exc_info()
        catch_exception_log(e)
    return model_parts

def join_model_words(noise_removed_text , model_parts):
    added_words = []
    for i in range(0,len(noise_removed_text)):
        document = noise_removed_text[i]
        if document.upper() in model_parts:
            if (i+1 < len(noise_removed_text)): 
                added_doc = noise_removed_text[i] + noise_removed_text[i+1]
                added_words.append(added_doc.upper())
    for word in added_words:
        noise_removed_text.append(word)
    return noise_removed_text

def sorted_nicely( l ): 
    """ Sort the given iterable in the way that humans expect.""" 
    convert = lambda text: int(text) if text.isdigit() else text 
    alphanum_key = lambda key: [ convert(c.upper()) for c in re.split('([0-9]+)', key) ] 
    return sorted(l, key = alphanum_key)

def order_serials(SerialList,text,serial_range_list):
    if (len(SerialList)==1):
        if any(word in serial_range_list for word in text):
            SerialList.append('UP')
            return SerialList
        else:
            return SerialList
    else:
        sorted_list = []
        s = set(SerialList)
        for x in sorted_nicely(s):
            sorted_list.append(x)
        return sorted_list

def regex_match_exp(document , list_expressions):
    result = 'false'
    serial_list = []
    for serial_regex in list_expressions:
        serial_list.append(re.compile(serial_regex))
    if any(compiled_reg.search(document.upper()) for compiled_reg in serial_list):
        result = 'true'
        return result
    else:
        return result

def get_similar_match(query,choices):
    result = []
    result = process.extractBests(query, choices , score_cutoff=80)
    if result != []:
        return 1
    else:
        return 0 

def get_similar_match2(query,choices):
    for choice in choices:
        if fuzz.token_set_ratio(choice , query) > 80:
            return 1
    return 0

def sort_similar_matches(word_list,text):
    return sorted(word_list, key=lambda x: difflib.SequenceMatcher(None, x, text).ratio(), reverse=True)

def sort_similar_matches2(word_list,text):
    return sorted(word_list, key=lambda x: fuzz.token_set_ratio(x, text), reverse=True)

def replace_remove_words(noise_removed_document):
    updated_noise_removed_document = []
    for word in noise_removed_document:
        for remove_word in remove_list:
            if remove_word in word:
                word = word.replace(remove_word , '')
        updated_noise_removed_document.append(word)
    return updated_noise_removed_document



def parse_search(text):

    list_of_matches = []
    if text == None:
        list_of_matches.append(json.dumps({'Error': 'Text is empty'}))
        return list_of_matches
    else:
        logging.info("The text is %s",text)
    lower_text = [word.lower() for word in text.split()]
    lower_text2 = []
    for word in lower_text:
        if (',' in word):
            split_input_words = word.split(',')
            for split_single_word in split_input_words:
                lower_text2.append(split_single_word)
        else:
            lower_text2.append(word)
    lower_text2 = list(set(lower_text2))
    noise_removed_original_text = [word for word in lower_text2 if word not in noise_list]
    noise_removed_text = [word for word in lower_text2 if word not in noise_list]
    noise_removed_text2 = [word.lower() for word in noise_removed_text if word not in country_abbs and len(word) > 2]
    list_of_matches = []
    split_document_list = split_words_from_list(document_list , noise_list)
    split_product_list = split_words_from_list(product_list , noise_list)
    split_document1_list = split_words_from_list(type1_documents , noise_list)
    split_product1_list = split_words_from_list(type1_products , noise_list)
    split_cat1_list = split_words_from_list(type2_category1 , noise_list)
    split_cat2_list = split_words_from_list(type2_category2 , noise_list)
    
    matching_words = []

    noise_removed_text_document = list(set(split_document_list) & set(noise_removed_text))
    noise_removed_text_product = list(set(split_product_list) & set(noise_removed_text))
    noise_removed_text_document1 = list(set(split_document1_list) & set(noise_removed_text))
    noise_removed_text_product1 = list(set(split_product1_list) & set(noise_removed_text))
    noise_removed_text_cat1 = list(set(split_cat1_list) & set(noise_removed_text))
    noise_removed_text_cat2 = list(set(split_cat2_list) & set(noise_removed_text))

    noise_removed_text_2 = noise_removed_text.copy()
    noise_removed_text2_2 = noise_removed_text2.copy()

    words_to_remove = []

    for document in type1_documents:
        noise_removed_document = [word.lower() for word in document.split() if word.lower() not in noise_list]
        matched_document_words = [word for word in noise_removed_document if any(word in splitword for splitword in noise_removed_text)]
        similar_list = [word.lower() for word in noise_removed_document if get_similar_match2(word,noise_removed_text2) == 1]
        if all(word in noise_removed_text_document1 for word in noise_removed_document):
            print("exact match found in " + document)
            for word in noise_removed_text_document1:
                matching_words.append(word)
            for word in noise_removed_document:
                words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Document': document}))
        elif ( noise_removed_document == matched_document_words ) :
            print("word for word match found in " + document)
            print(f"matched_document_words : {matched_document_words}")
            print(f"similar_list : {similar_list}")
            for word in noise_removed_document:
                matching_words.append(word)
            list_of_matches.append(json.dumps({'Document': document}))
        elif set(noise_removed_document) == set(similar_list):
            print("similar match found in " + document)
            print(f"matched_document_words : {matched_document_words}")
            print(f"similar_list : {similar_list}")
            for word in noise_removed_document:
                matching_words.append(word)
            temp_text = noise_removed_text2.copy()
            for word in temp_text:
                if any(word in similar_word for similar_word in similar_list):
                    words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Document': document}))
        
    for document in type1_products:
        noise_removed_document = [word.lower() for word in document.split() if word.lower() not in noise_list]
        matched_document_words = [word for word in noise_removed_document if any(word in splitword for splitword in noise_removed_text)]
        similar_list = [word.lower() for word in noise_removed_document if get_similar_match2(word,noise_removed_text2) == 1]
        if all(word in noise_removed_text_product1 for word in noise_removed_document):
            print("exact match found in " + document)
            for word in noise_removed_text_product1:
                matching_words.append(word)
            for word in noise_removed_document:
                words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Product': document}))
        elif ( noise_removed_document == matched_document_words ) :
            print("word for word match found in " + document)
            print(f"matched_document_words : {matched_document_words}")
            print(f"similar_list : {similar_list}")
            for word in noise_removed_document:
                matching_words.append(word)
            list_of_matches.append(json.dumps({'Product': document}))
        elif set(noise_removed_document) == set(similar_list):
            print("similar match found in " + document)
            print(f"matched_document_words : {matched_document_words}")
            print(f"similar_list : {similar_list}")
            for word in noise_removed_document:
                matching_words.append(word)
            temp_text = noise_removed_text2.copy()
            for word in temp_text:
                if any(word in similar_word for similar_word in similar_list):
                    words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Product': document}))
    

    for document in type2_category1:
        noise_removed_document = [word.lower() for word in document.split() if word.lower() not in noise_list]
        matched_document_words = [word for word in noise_removed_document if any(word in splitword for splitword in noise_removed_text_2)]
        similar_list = [word.lower() for word in noise_removed_document if get_similar_match2(word,noise_removed_text2_2) == 1]
        if all(word in noise_removed_text_cat1 for word in noise_removed_document):
            print("exact match found in " + document)
            for word in noise_removed_text_cat1:
                matching_words.append(word)
            for word in noise_removed_document:
                words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Category1': document}))
        elif ( noise_removed_document == matched_document_words ) :
            print("word for word match found in " + document)
            for word in noise_removed_document:
                matching_words.append(word)
            list_of_matches.append(json.dumps({'Category1': document}))
        elif set(noise_removed_document) == set(similar_list):
            print("similar match found in " + document)
            for word in noise_removed_document:
                matching_words.append(word)
            temp_text = noise_removed_text2_2.copy()
            for word in temp_text:
                if any(word in similar_word for similar_word in similar_list):
                    words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Category1': document}))
        
    for document in type2_category2:
        noise_removed_document = [word.lower() for word in document.split() if word.lower() not in noise_list]
        matched_document_words = [word for word in noise_removed_document if any(word in splitword for splitword in noise_removed_text_2)]
        similar_list = [word.lower() for word in noise_removed_document if get_similar_match2(word,noise_removed_text2_2) == 1]
        if all(word in noise_removed_text_cat2 for word in noise_removed_document):
            for word in noise_removed_text_cat2:
                matching_words.append(word)
            for word in noise_removed_document:
                words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Category2': document}))
        elif ( noise_removed_document == matched_document_words ) :
            print("word for word match found in " + document)
            for word in noise_removed_document:
                matching_words.append(word)
            list_of_matches.append(json.dumps({'Category2': document}))
        elif set(noise_removed_document) == set(similar_list):
            print("similar match found in " + document)
            print(f"matched_document_words : {matched_document_words}")
            print(f"similar_list : {similar_list}")
            print(f"noise_removed_document : {noise_removed_document}")
            for word in noise_removed_document:
                matching_words.append(word)
            temp_text = noise_removed_text2_2.copy()
            for word in temp_text:
                if any(word in similar_word for similar_word in similar_list):
                    words_to_remove.append(word)
            list_of_matches.append(json.dumps({'Category2': document}))

    for word in words_to_remove:
        if word in noise_removed_text:
            noise_removed_text.remove(word)
        if word in noise_removed_text2:
            noise_removed_text2.remove(word)
        if word in noise_removed_text_2:
            noise_removed_text_2.remove(word)
        if word in noise_removed_text2_2:
            noise_removed_text2_2.remove(word)

    print(f"noise_removed_text : {noise_removed_text}")
    print(f"noise_removed_text2 : {noise_removed_text2}")

    for i in range(0,len(document_acro)):
        if document_acro[i].lower() in noise_removed_original_text:
            matching_words.append(document_acro[i].lower())
            list_of_matches.append(json.dumps({'Document': document_full[i]}))

    for i in range(0,len(product_acro)):
        if product_acro[i].lower() in noise_removed_original_text:
            matching_words.append(product_acro[i].lower())
            list_of_matches.append(json.dumps({'Product': product_full[i]}))

    noise_removed_text2 = [word for word in noise_removed_text if len(word) > 3]
    for i in range(0,len(languages)):
        if languages[i].lower() in noise_removed_text:
            matching_words.append(languages[i].lower())
            list_of_matches.append(json.dumps({'Languages': languages[i]}))
        elif (get_similar_match2(languages[i].lower(),noise_removed_text2) == 1 and len(languages[i].lower()) > 3) :
            matching_words.append(languages[i].lower())
            list_of_matches.append(json.dumps({'Languages': languages[i]}))

    noise_removed_text2 = [word for word in noise_removed_text if len(word) >= 3]

    model_parts = get_model_parts(model_expressions)
    model_parts.append('SN')
    model_parts.append('S/N')
    model_parts.append('S#')
    model_parts.append('SN#')
    model_parts.append('#')
    noise_removed_text = join_model_words(noise_removed_text , model_parts)
    model_temp = noise_removed_text.copy()
    for document in model_temp:
        result = regex_match_exp(document , model_expressions)
        if result == 'true':
            matching_words.append(document)
            noise_removed_text.remove(document)
            list_of_matches.append(json.dumps({'Model': document}))
    
    serial_temp = noise_removed_text.copy()
    for document in serial_temp:
        result = regex_match_exp(document , serial_expressions)
        if result == 'true':
            matching_words.append(document)
            list_of_matches.append(json.dumps({'Serial': document}))

    DocumentList = []
    ModelList = []
    SerialList = []
    ProductList = []
    LanguageList = []
    Cat1List = []
    Cat2List = []
    for v in list_of_matches:
        j = json.loads(v)
        for key, value in j.items():
            if key == 'Document':
                DocumentList.append(value)
            if key == 'Product':
                ProductList.append(value)
            if key == 'Model':
                ModelList.append(value.upper())
            if key == 'Serial':
                SerialList.append(value.upper())
            if key == 'Languages':
                LanguageList.append(value.upper())
            if key == 'Category1':
                Cat1List.append(value)
            if key == 'Category2':
                Cat2List.append(value)
    DocumentPartialList1 = search_partial_matches(noise_removed_text2 , type1_documents , split_document1_list)
    ProductPartialList1 = search_partial_matches(noise_removed_text2 , type1_products , split_product1_list)
    Cat1PartialList1 = search_partial_matches(noise_removed_text2_2 , type2_category1 , split_cat1_list)
    Cat2PartialList1 = search_partial_matches(noise_removed_text2_2 , type2_category2 , split_cat2_list)

    DocumentList = list(set(DocumentList) |  set(DocumentPartialList1))
    DocumentList = sort_similar_matches2(DocumentList,text)
    ModelList = list(set(ModelList))
    SerialList = list(set(SerialList))
    LanguageList = list(set(LanguageList))
    ProductList = list(set(ProductList) |  set(ProductPartialList1))
    ProductList = sort_similar_matches2(ProductList,text)
    Cat1List = list(set(Cat1List) |  set(Cat1PartialList1))
    Cat1List = sort_similar_matches2(Cat1List,text)
    Cat2List = list(set(Cat2List) |  set(Cat2PartialList1))
    Cat2List = sort_similar_matches2(Cat2List,text)
    


    temp_product_list = []
    temp_model_list = []

    
    SerialList = [word for word in SerialList if not any(word in otherword  and len(word) != len(otherword) for otherword in SerialList )]
    SerialList = order_serials(SerialList,lower_text2,serial_range_list)
    ResultList = list(set(DocumentList + ModelList + ProductList + SerialList + LanguageList + Cat1List + Cat2List))
    ResultSplit = []
    for word in ResultList:
        try:
           word.isalpha()
           for splitword in word.split():
               ResultSplit.append(splitword.lower())
        except:
            pass
    
        
    OtherList1 = [word for word in noise_removed_text if all(word.lower() not in singleword.lower() for singleword in set(matching_words))]
    OtherList2 = [word for word in OtherList1 if all(singleword.lower() not in word.lower() for singleword in ResultSplit)]

    WordsToSkip = DocumentList + Cat1List + Cat2List + ProductList
    query = re.compile('|'.join(map(re.escape, WordsToSkip)))
    resultwords = query.sub("", text)
    OtherNew = []
    OtherNew.append(resultwords)
    OtherNew = list(set(OtherNew))

    json_of_matches = []
    json_of_matches.append(json.dumps({'Document': DocumentList,'Product': ProductList,'Category1': Cat1List,'Category2': Cat2List,'Model': ModelList,'Serial': SerialList , 'ManufacturingCountry' : LanguageList , 'Others': OtherNew, 'Input': lower_text}))
    
    return json_of_matches
