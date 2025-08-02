import glob
import pandas as pd
import os
from datetime import datetime, timedelta
from database.sql_connector import kbbio_engine, kbbio_connector, kbe_connector, kbe_engine
from database.busy_data_processor import BusyDataProcessor, get_filename, get_compname, get_date
from database.tally_data_processor import get_compname_tally,get_date_tally,get_filename_tally
from database.tally_data_processor import TallyDataProcessor
from database.models.base import KBBIOBase, KBEBase
from database.db_crud import DatabaseCrud
from logging_config import logger
from utils.common_utils import busyuk_tables, tally_tables , busyrm_tables
from utils.email import email_send
from main_reports.reports import Reports
from database.tally_data_processor import get_exchange_rate_in_inr
import requests



report_to_table_key = {

    "sales": "tally_sales",
    "sales-return": "tally_sales_return",
    "purchase": "tally_purchase",
    "purchase-return": "tally_purchase_return",
    "payments": "tally_payments",
    "receipts": "tally_receipts",
    "journal": "tally_journal"
    
    }


def delete_tally_data(start_date: str, end_date: str, file_date: str, commit: bool):
    KBEBase.metadata.create_all(kbe_engine)
    tally_files = glob.glob("E:\\automated_tally_downloads\\" + f"**\\*{file_date}.xlsx", recursive=True)

    if not tally_files:
        logger.info(f"No files found for file date: {file_date}")
        return

    delete_tally_data_mc_wise = DatabaseCrud(kbe_connector)

    for file_path in tally_files:
        try:
            file_name = os.path.basename(file_path)
            mc = get_compname_tally(file_path).replace("_", " ")

            if mc == 'Unknown Company':
                logger.info(f"Skipping file '{file_name}' because material centre is Unknown Company.")
                continue

            # Apply special start date for UK KB VEG
            mc_start_date = "2025-04-01" if mc == "UK KB Veg" else start_date

            report_type = get_filename_tally(file_path).lower()
            table_name = report_to_table_key.get(report_type)

            if not table_name:
                logger.warning(f"Unknown report type '{report_type}' in file '{file_name}', skipping.")
                continue

            logger.info(f"Deleting data from table '{table_name}' for material centre '{mc}' from {mc_start_date} to {end_date}, based on file '{file_name}'.")

            delete_tally_data_mc_wise.delete_tally_material_centre_and_datewise(
                table_name=table_name,
                start_date=mc_start_date,
                end_date=end_date,
                material_centre=[mc],
                commit=commit
            )
        except Exception as e:
            logger.error(f"Error processing file '{file_path}': {e}")
            continue

def import_busy_data(filename: str):
    KBBIOBase.metadata.create_all(kbbio_engine)
    KBEBase.metadata.create_all(kbe_engine)

    base_path = r"E:\automated_busy_downloads"
    pattern = os.path.join(base_path, "**", f"*{filename}.xlsx")
    busy_files = glob.glob(pattern, recursive=True)
    

    if not busy_files:
        logger.critical(f"❌ No matching Busy files found for pattern: *{filename}.xlsx")
        return

    mapping = {
        # --- KBBIO (comp0003) ---
        ('purchase', 'comp0003'): ('busyrm_purchase', kbbio_connector),
        ('purchase_return', 'comp0003'): ('busyrm_purchase_return', kbbio_connector),
        ('purchase_order', 'comp0003'): ('busyrm_purchase_order', kbbio_connector),
        ('material_issued_to_party', 'comp0003'): ('busyrm_mitp', kbbio_connector),
        ('material_received_from_party', 'comp0003'): ('busyrm_mrfp', kbbio_connector),
        ('stock_transfer', 'comp0003'): ('busyrm_stock_transfer', kbbio_connector),
        ('stock_journal', 'comp0003'): ('busyrm_stock_journal', kbbio_connector),
        ('production', 'comp0003'): ('busyrm_production', kbbio_connector),
        ('master_accounts', 'comp0003'): ('busyrm_acc', kbbio_connector),
        ('items', 'comp0003'): ('busyrm_items', kbbio_connector),

        # --- KBE (comp0022) ---
        ('purchase', 'comp0022'): ('busyuk_purchase', kbe_connector),
        ('purchase_order', 'comp0022'): ('busyuk_purchase_orders', kbe_connector),
        ('items', 'comp0022'): ('busyuk_items', kbe_connector),
    }

    for file in busy_files:
        print(file)
        report_type = get_filename(file)
        comp_name = get_compname(file)
        key = (report_type, comp_name)

        logger.info(f"Report: {report_type}, Company: {comp_name}")

        if key not in mapping:
            logger.warning(f"⚠️ No mapping found for ({report_type}, {comp_name}) — Skipping file: {file}")
            continue

        table_name, connector = mapping[key]
        try:
            data = BusyDataProcessor(file).clean_and_transform()
            conn = DatabaseCrud(connector)
            conn.import_data(table_name, data, commit=True)
            logger.info(f"✅ Successfully imported data into '{table_name}' from '{file}'")
        except Exception as e:
            logger.error(f"❌ Failed to import '{comp_name}' into '{table_name}': {e}")

def import_tally_data(date):
    KBEBase.metadata.create_all(kbe_engine)
    
    tally_files = glob.glob("E:\\automated_tally_downloads\\" + f"**\\*{date}.xlsx", recursive=True)
    if len(tally_files) != 0:
        for file in tally_files:
            excel_data = TallyDataProcessor(file)
            importer = DatabaseCrud(kbe_connector)
            if get_filename_tally(file) == 'sales':
                importer.import_data('tally_sales', excel_data.clean_and_transform(), commit=True)
    
            if get_filename_tally(file) == 'sales-return':
                importer.import_data('tally_sales_return', excel_data.clean_and_transform(), commit=True)

            if get_filename_tally(file) == 'purchase':
                importer.import_data('tally_purchase', excel_data.clean_and_transform(), commit=True)
    
            if get_filename_tally(file) == 'purchase-return':
                importer.import_data('tally_purchase_return', excel_data.clean_and_transform(), commit=True)
            
            if get_filename_tally(file) == 'payments':
                importer.import_data('tally_payments', excel_data.clean_and_transform(), commit=True)

            if get_filename_tally(file) == 'receipts':
                importer.import_data('tally_receipts', excel_data.clean_and_transform(), commit=True)

            if get_filename_tally(file) == 'journal':
                importer.import_data('tally_journal', excel_data.clean_and_transform(), commit=True)
                
            # if get_filename_tally(file) == 'sales-detailed':
            #     importer.import_data("tally_sales_detailed",excel_data.clean_and_transform(),commit=True)

            # if get_filename_tally(file) == 'sales-return-detailed':
            #     importer.import_data("tally_sales_return_detailed",excel_data.clean_and_transform(),commit=True)
                
                        
            # if get_compname_tally(file) == 'sales-return-detailed':
            #     importer.import_data("tally_sales_details",excel_data.clean_and_transform(),commit=True)

            # if get_filename_tally(file) == 'accounts':
            #     importer.import_accounts_data(df=excel_data.clean_and_transform(), commit=True)

            # if get_filename_tally(file) == 'items':
            #     importer.import_data('tally_items', excel_data.clean_and_transform(), commit=True)

                logger.info(f"{get_filename_tally(file)} and {get_compname(file)} imported into database.. ")

    else:
        logger.critical("No File for today's date found to import in database")

def import_tally_data_mid(date):
    KBEBase.metadata.create_all(kbe_engine)
    
    tally_files = glob.glob("E:\\tally_daily\\" + f"**\\*{date}.xlsx", recursive=True)
    if len(tally_files) != 0:
        for file in tally_files:
            excel_data = TallyDataProcessor(file)
            importer = DatabaseCrud(kbe_connector)
            if get_filename_tally(file) == 'sales':
                importer.import_data('tally_sales', excel_data.clean_and_transform(), commit=True)
    
            if get_filename_tally(file) == 'sales-return':
                importer.import_data('tally_sales_return', excel_data.clean_and_transform(), commit=True)

            if get_filename_tally(file) == 'purchase':
                importer.import_data('tally_purchase', excel_data.clean_and_transform(), commit=True)
    
            if get_filename_tally(file) == 'purchase-return':
                importer.import_data('tally_purchase_return', excel_data.clean_and_transform(), commit=True)
            
            if get_filename_tally(file) == 'payments':
                importer.import_data('tally_payments', excel_data.clean_and_transform(), commit=True)

            if get_filename_tally(file) == 'receipts':
                importer.import_data('tally_receipts', excel_data.clean_and_transform(), commit=True)

            if get_filename_tally(file) == 'journal':
                importer.import_data('tally_journal', excel_data.clean_and_transform(), commit=True)
                
            if get_filename_tally(file) == 'sales-detailed':
                importer.import_data("tally_sales_detailed",excel_data.clean_and_transform(),commit=True)

            if get_filename_tally(file) == 'sales-return-detailed':
                importer.import_data("tally_sales_return_detailed",excel_data.clean_and_transform(),commit=True)
                
                        
            # if get_compname_tally(file) == 'sales-return-detailed':
            #     importer.import_data("tally_sales_details",excel_data.clean_and_transform(),commit=True)

            # if get_filename_tally(file) == 'accounts':
            #     importer.import_accounts_data(df=excel_data.clean_and_transform(), commit=True)

            # if get_filename_tally(file) == 'items':
            #     importer.import_data('tally_items', excel_data.clean_and_transform(), commit=True)

                logger.info(f"{get_filename_tally(file)} and {get_compname(file)} imported into database.. ")

    else:
        logger.critical("No File for today's date found to import in database")

def delete_tally_data_mid(start_date: str, end_date: str, file_date: str, commit: bool):
    KBEBase.metadata.create_all(kbe_engine)
    tally_files = glob.glob(f"E:\\tally_daily\\**\\*{file_date}.xlsx", recursive=True)

    if not tally_files:
        logger.info(f"No files found for file date: {file_date}")
        return

    delete_tally_data_mc_wise = DatabaseCrud(kbe_connector)

    for file_path in tally_files:
        try:
            file_name = os.path.basename(file_path)
            mc = get_compname_tally(file_path).replace("_", " ")
            if mc == 'Unknown Company':
                logger.info(f"Skipping file '{file_name}' because material centre is Unknown Company.")
                continue
            report_type = get_filename_tally(file_path).lower()
            table_name = report_to_table_key.get(report_type)

            if not table_name:
                logger.warning(f"Unknown report type '{report_type}' in file '{file_name}', skipping.")
                continue
            logger.info(f"Deleting data from table '{table_name}' for material centre '{mc}' based on file '{file_name}'.")
            delete_tally_data_mc_wise.delete_tally_material_centre_and_datewise(
                table_name=table_name,
                start_date=start_date,
                end_date=end_date,
                material_centre=[mc],
                commit=commit
            )

        except Exception as e:
            logger.error(f"Error processing file '{file_path}': {e}")
            continue


def delete_busy_data(start_date, end_date):
    KBBIOBase.metadata.create_all(kbbio_engine)
    KBEBase.metadata.create_all(kbe_engine)

    file_type = f"{start_date} to {end_date}"

    base_path = r"E:\automated_busy_downloads"
    pattern = os.path.join(base_path, "**", f"*{file_type}.xlsx")
    xlsx_files = glob.glob(pattern, recursive=True)

    # Mapping of (report_type, company) → (table_name, connector)
    mapping = {
        ('purchase', 'comp0003'): ('busyrm_purchase', kbbio_connector),
        ('purchase_return', 'comp0003'): ('busyrm_purchase_return', kbbio_connector),
        ('purchase_order', 'comp0003'): ('busyrm_purchase_order', kbbio_connector),
        ('material_issued_to_party', "comp0003"): ('busyrm_mitp', kbbio_connector),
        ('material_received_from_party', "comp0003"): ('busyrm_mrfp', kbbio_connector),
        ('master_accounts', 'comp0003'): ('busyrm_acc', kbbio_connector),
        ('items', 'comp0003'): ('busyrm_items', kbbio_connector),
        ('stock_transfer', 'comp0003'): ('busyrm_stock_transfer', kbbio_connector),
        ('stock_journal', 'comp0003'): ('busyrm_stock_journal', kbbio_connector),
        ('production', 'comp0003'): ('busyrm_production', kbbio_connector),
        ('items', 'comp0022'): ('busyuk_items', kbe_connector),
        ('purchase', 'comp0022'): ('busyuk_purchase', kbe_connector),
        ('purchase_order', 'comp0022'): ('busyuk_purchase_orders', kbe_connector),
    }

    # Tables that should NOT be deleted by date (no 'date' column), only truncated
    truncate_only_reports = ['items', 'master_accounts']

    for file_path in xlsx_files:
        file_name = os.path.basename(file_path)
        comp_name = get_compname(file_name)
        report_type = get_filename(file_name)

        if not comp_name or not report_type:
            logger.warning(f"Unable to parse company or report type from file '{file_name}'. Skipping.")
            continue

        logger.info(f"Found file: {file_name} | Company: {comp_name}, Report: {report_type}")

        key = (report_type, comp_name)

        if key in mapping:
            table_name, connector = mapping[key]
            conn = DatabaseCrud(connector)

            if report_type not in truncate_only_reports:
                try:
                    deleted_rows = conn.delete_date_range_query(
                        table_name=table_name,
                        start_date=start_date,
                        end_date=end_date,
                        commit=True
                    )
                    logger.info(f"Deleted rows in '{table_name}' from {start_date} to {end_date}")
                except Exception as e:
                    logger.error(f"Failed to delete date range in {table_name}: {e}")
                    continue

            # Truncate only for specific master data tables
            if report_type in truncate_only_reports:
                try:
                    conn.truncate_table(table_name, commit=True)
                    logger.info(f"Truncated table '{table_name}'")
                except Exception as e:
                    logger.error(f"Failed to truncate table {table_name}: {e}")
        else:
            logger.warning(f"No mapping found for ({report_type}, {comp_name}). Skipping file.")
