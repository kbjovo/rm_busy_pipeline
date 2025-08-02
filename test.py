import sys
import time
from datetime import date, datetime, timedelta
import pandas as pd
from busy import main_busy
from database import main_db, tally_data_processor
from database.db_crud import DatabaseCrud
from logging_config import logger
from tally import main_tally, tally_utils
from utils.common_utils import ( fcy_company_all, comp_mid)



def fcy_daily_mid():
    fromdate = (datetime.today().date()-timedelta(days=15)).strftime('%Y-%m-%d')
    today = datetime.today().date().strftime('%Y-%m-%d')
    main_tally.fcy_exporting_data_time(fromdate=fromdate, todate=today,
                                company=list(fcy_company_all.keys()),
                                filename=today)
    main_db.delete_tally_data_mid(start_date=fromdate,end_date=today, file_date=today, commit=True)
    main_db.import_tally_data_mid(date=today)

def tally_kbexports_mid():
    fromdate = (datetime.today().date()-timedelta(days=15)).strftime('%Y-%m-%d')
    today = datetime.today().date().strftime('%Y-%m-%d')
    main_tally.exporting_data1(company=list(comp_mid.keys()), 
                                fromdate=fromdate, 
                                todate=today, 
                                filename=today)
    
    main_db.delete_tally_data_mid(start_date=fromdate,end_date=today, file_date=today, commit=True)
    main_db.import_tally_data_mid(date=today)




if __name__ =="__main__":
    fcy_daily_mid()
    tally_kbexports_mid()
    
