import sys
import time
from datetime import date, datetime, timedelta
import pandas as pd
from busy import main_busy
from database import main_db, tally_data_processor
from database.db_crud import DatabaseCrud
from logging_config import logger
from tally import main_tally, tally_utils
from utils.common_utils import (company_dict_kaybee_exports, fcy_company, all_columner_comp)
from database.sql_connector import kbe_engine
from database.models.base import KBEBase
from database.tally_data_processor import apply_transformation_detailed
from database import busy_data_processor
from busy.export_busy_reports import handle_purchase_format
from xlwings import view
import glob
import os
from typing import Optional
from database.busy_data_processor import BusyDataProcessor, get_filename, get_compname, get_date
from database.sql_connector import kbbio_engine, kbbio_connector, kbe_connector, kbe_engine
from database.models.base import KBBIOBase, KBEBase
from database.db_crud import DatabaseCrud

def daily_busy_purchase():
    date1 = "2025-04-01"
    date2 = datetime.today().date().strftime('%Y-%m-%d')
    
    file_name = f'{date1} to {date2}'
    main_busy.exporting_purchase(start_date= date1, end_date= date2, 
                            filename= file_name)
    time.sleep(1)
    main_db.delete_busy_data(start_date=date1, end_date=date2)
    main_db.import_busy_data(filename= file_name)
    
def daily_busy_stock():
    date1 = "2025-04-01"
    date2 = datetime.today().date().strftime('%Y-%m-%d')
    
    file_name = f'{date1} to {date2}'
    main_busy.exporting_stock(start_date= date1, end_date= date2, 
                            filename= file_name)
    time.sleep(1)
    main_db.delete_busy_data(start_date=date1, end_date=date2)
    main_db.import_busy_data(filename= file_name)
    
def busy_material_masters():

    fromdate = "01-04-2025"
    todate = datetime.today().strftime("%d-%m-%Y")
    fromdate_str = datetime.strptime(fromdate, "%d-%m-%Y").strftime("%Y-%m-%d")
    todate_str = datetime.strptime(todate, "%d-%m-%Y").strftime("%Y-%m-%d")
    file_name = f'{fromdate_str} to {todate_str}'
    main_busy.exporting_master_and_material(from_date= fromdate, to_date=todate, filename= file_name, send_email= False)
    time.sleep(1)
    main_db.delete_busy_data(start_date=fromdate_str, end_date=todate_str)
    main_db.import_busy_data(filename=file_name)


if __name__ == "__main__":
    daily_busy_purchase()
    daily_busy_stock()
    busy_material_masters()
 
    









