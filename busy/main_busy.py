import glob
import os
import time
from datetime import datetime, timedelta
import pyautogui as pg
from busy import busy_utils, export_busy_reports
from dotenv import load_dotenv
from logging_config import logger
from utils import email
from typing import Optional
import pandas as pd


load_dotenv('.env')


companies = [ 'comp0022']


# sales_dict = {'trans_list': [export_busy_reports.select_sales_list, 
#                                    export_busy_reports.select_salesreturn_list, 
#                                    export_busy_reports.select_salesorder_list,
#                                    ], 
#                 'reports': ['sales', 'sales_return', "sales_order",
#                                     ]}

material_dict = {'trans_list': [export_busy_reports.select_mrfp_list, 
                                export_busy_reports.select_mitp_list,
                                ], 
                'reports': ["material_received_from_party",
                            "material_issued_to_party",
                            ]}

stock_dict = {"trans_list": [export_busy_reports.select_stock_transfer_list, 
                             export_busy_reports.select_stock_journal_list, 
                             export_busy_reports.select_production_list, 
                             ], 
               "reports": ["stock_transfer", "stock_journal", "production", 
                           ]}

purchase_dict = {'trans_list': [
                                export_busy_reports.select_purchase_list,
                                export_busy_reports.select_purchase_order_list,
                                export_busy_reports.select_purchase_return_list,
                                ], 
                 'reports': ["purchase", "purchase_order", "purchase_return",
                            ]}



# def exporting_sales(start_date:str , end_date:str, filename:str, send_email:bool):

#     busy_utils.open_busy()
    
#     for comp in companies:

#         busy_utils.company_selection(comp_code = comp)
        
#         try:
#             busy_utils.busy_login(username= os.getenv('BUSY_USERNAME'),
#                             password= os.getenv('BUSY_PASSWORD'))
#             logger.info(f"Logged into Busy of {comp} successfully...")
#         except Exception as e:
#             logger.critical(f"Logging into Busy of {comp} Failed! : {e}")
        
#         for rep_func, report in zip(sales_dict['trans_list'], sales_dict['reports']):
#             if comp != "comp0005" and report == "sales_order" and rep_func == export_busy_reports.select_salesorder_list:
#                 continue
#             else:
#                 export_busy_reports.transaction_report_selection(report= rep_func)

#                 startdate_str = datetime.strptime(start_date, '%Y-%m-%d').strftime("%d-%m-%Y")
#                 todate_str = datetime.strptime(end_date, '%Y-%m-%d').strftime("%d-%m-%Y")
#                 try:
#                     export_busy_reports.list_format(report_type= report, 
#                                     start_date= startdate_str, 
#                                     end_date= todate_str)
#                     logger.info(f"Generated data for {comp} and {report} to export successfully...")
#                 except Exception as e:
#                     logger.critical(f"Data Generation for {comp} and {report} Failed! : {e}")

#                 try:
#                     busy_utils.export_format(report_type = report, company = comp, 
#                                             filename= f"{comp}_{report}_{filename}")
#                     logger.info(f"Exported data for {comp} and {report} successfully...")
#                 except Exception as e:
#                     logger.critical(f"Exporting Data for {comp} and {report} Failed! : {e}")
    
#                 try:
#                     busy_utils.return_to_busy_home(esc=3)
#                     time.sleep(5)

#                     logger.info(f"Report Generated for {comp} and {report} successfully and back to busy home...")
#                 except Exception as e:
#                     logger.critical(f"Failed to go back busy home! : {e}")

#         try:    
#             busy_utils.change_company()
#             time.sleep(5)
#             pg.press('enter')
#             logger.info(f"Successfully came to company page after {comp} page...")
#         except Exception as e:
#             logger.critical(f"Failed to go to company page! : {e}")

#     time.sleep(2)

#     busy_utils.find_img(img='busy/images/quit_at_login.png')
#     pg.click()
#     time.sleep(5)
#     pg.press('e')   
#     pg.press('enter')
#     logger.info("Quit Busy Successfully!")

#     if send_email:
#         receivers = ['shilpa@kaybeeexports.com', 'yerunkar.pradnya@kaybeeexports.com', 'sayali@kaybeeexports.com', 'hitesh@kaybeeexports.com']
#         cc = ['s.gaurav@kaybeeexports.com', 'danish@kaybeeexports.com']
#         attachment_path = glob.glob("E:\\automated_busy_downloads\\" + f"**\\*sales*{filename}.xlsx", recursive=True)

#         subj_sales = f"KB Companies ['Sales, Sales Voucher and Sales Order'] data of {todate_str}"
#         body_sales = f"Kindly find the attached 'Sales, Sales Voucher and Sales Order' data of {companies} from {startdate_str} to {todate_str}" 
#         attachment_path_sales = []
#         for file in attachment_path:
#             if 'sale' in file:
#                 attachment_path_sales.append(file) 
#         if len(attachment_path_sales) != 0:
#             try:
#                 email.email_send(reciever=receivers, cc = cc,
#                                 subject= subj_sales, 
#                                 contents= body_sales, 
#                                 attachemnts= attachment_path_sales)
#                 logger.info("Attachments (All Sales) emailed successfully... ")
#             except Exception as e:
#                 logger.critical(f"Failed to email the attachment for (All Sales)! : {e}")
#         else:
#             logger.critical("No data for (All Sales) exported today")


#         subj_sales_order = f"KBBIO Sales Order of {todate_str}"
#         attachment_path_sales_order = fr"E:\automated_busy_downloads\comp0005\sales_order\comp0005_sales_order_{filename}.xlsx"
#         body_sales_order = f"Kinldy find the Sales Order of {todate_str}"
#         if attachment_path_sales_order:
#             try:
#                 email.email_send(reciever="rajani@kaybeebio.com", cc = ["s.gaurav@kaybeeexports.com", "pranjal@kaybeebio.com"],
#                                 subject= subj_sales_order, 
#                                 contents= body_sales_order, 
#                                 attachemnts= attachment_path_sales_order)
#                 logger.info("Sales Order emailed successfully... ")
#             except Exception as e:
#                 logger.critical(f"Failed to email the attachment for Sales Order! : {e}")
#         else:
#             logger.critical("No data for Sales_Order exported today")
#     else:
#         logger.info(f"Busy Sales email not sent as per the argument given.")



def exporting_purchase(start_date: str, end_date: str, filename: str):
    busy_utils.open_busy()
    time.sleep(1)
    pg.press('enter')

    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    for comp in companies:
        if comp == "comp0022" and start_dt < datetime(2025, 4, 1):
            logger.info(f"⏭️ Skipping {comp} because start_date is before 2025-04-01")
            continue
        busy_utils.company_selection(comp_code=comp)

        try:
            busy_utils.busy_login(username=os.getenv('BUSY_USERNAME'),
                                  password=os.getenv('BUSY_PASSWORD'))
            logger.info(f"✅ Logged into Busy of {comp} successfully...")
            time.sleep(1)
            pg.press('enter')
        except Exception as e:
            logger.critical(f"❌ Login failed for {comp}: {e}")
            continue  # Skip to next company if login fails

        # Determine which reports to run
        if comp == "comp0022":
            rep_pairs = zip(purchase_dict['trans_list'][:2], purchase_dict['reports'][:2])
        else:
            rep_pairs = zip(purchase_dict['trans_list'], purchase_dict['reports'])

        for rep_func, report in rep_pairs:
            try:
                export_busy_reports.transaction_report_selection(report=rep_func)

                startdate_str = datetime.strptime(start_date, '%Y-%m-%d').strftime("%d-%m-%Y")
                todate_str = datetime.strptime(end_date, '%Y-%m-%d').strftime("%d-%m-%Y")

                export_busy_reports.purchase_list(start_date=startdate_str, end_date=todate_str,
                                                  report=report, comp=comp)
                logger.info(f"📋 Data generated for {comp} - {report}")

                busy_utils.export_format(report_type=report, company=comp,
                                         filename=f"{comp}_{report}_{filename}")
                logger.info(f"💾 Exported {comp} - {report} to Excel")

            except Exception as e:
                logger.critical(f"❌ Failed for {comp} - {report}: {e}")

            # Return to Busy home after each report
            try:
                busy_utils.return_to_busy_home(esc=3)
                time.sleep(5)
                logger.info(f"🏠 Returned to Busy home from {report}")
            except Exception as e:
                logger.critical(f"⚠️ Failed to return to home after {report}: {e}")

        # After company loop
        try:
            busy_utils.change_company()
            time.sleep(5)
            pg.press('enter')
            logger.info(f"🔄 Changed from {comp} to company selection screen")
        except Exception as e:
            logger.critical(f"❌ Failed to return to company selection after {comp}: {e}")

    # Exit Busy
    time.sleep(2)
    try:
        busy_utils.find_img(img='busy/images/quit_at_login.png')
        pg.click()
        time.sleep(5)
        pg.press('e')
        pg.press('enter')
        logger.info("✅ Quit Busy successfully")
    except Exception as e:
        logger.critical(f"❌ Failed to quit Busy: {e}")

    
def exporting_master_and_material(from_date: str, to_date: str, filename: str, send_email: bool):

    from_date_obj = datetime.strptime(from_date, "%d-%m-%Y")
    to_date_obj = datetime.strptime(to_date, "%d-%m-%Y")
    from_date_str = from_date_obj.strftime("%Y-%m-%d")
    to_date_str = to_date_obj.strftime("%Y-%m-%d")

    busy_utils.open_busy()

    for comp in companies:
        comp_clean = comp.strip().lower()
        if comp == "comp0022" and from_date_obj < datetime(2025, 4, 1):
            logger.info(f"⏭️ Skipping {comp} because start_date is before 2025-04-01")
            continue

        busy_utils.company_selection(comp_code=comp)

        try:
            busy_utils.busy_login(
                username=os.getenv('BUSY_USERNAME'),
                password=os.getenv('BUSY_PASSWORD')
            )
            logger.info(f"Logged into Busy of {comp} successfully...")
        except Exception as e:
            logger.critical(f"Logging into Busy of {comp} Failed! : {e}")
            continue  # Move to next company if login fails

        if comp_clean == 'comp0022':
            try:
                export_busy_reports.select_masters()
                export_busy_reports.select_items(comp=comp_clean)
                busy_utils.export_format(
                    report_type="items",
                    company=comp,
                    filename = f"{comp}_items_{from_date_str} to {to_date_str}.xlsx"
                )
                logger.info(f"Items Data for {comp} generated successfully...")
                busy_utils.return_to_busy_home(esc=5)
            except Exception as e:
                logger.critical(f"Items export for {comp} failed: {e}")

            try:
                busy_utils.change_company()
                time.sleep(5)
                pg.press('enter')
                logger.info(f"Moved to company selection page after {comp}...")
            except Exception as e:
                logger.critical(f"Failed to change company after {comp}: {e}")

            continue  # Skip rest of loop for comp0022

        # --- All other companies proceed as normal ---
        for rep_func, report in zip(material_dict['trans_list'], material_dict['reports']):
            export_busy_reports.transaction_report_selection(report=rep_func)

            try:
                export_busy_reports.material_list_rm(
                    report=report,
                    start_date=from_date,
                    end_date=to_date
                )
                logger.info(f"Generated data for {comp} and {report}...")
            except Exception as e:
                logger.critical(f"Data Generation for {comp} and {report} Failed: {e}")

            try:
                busy_utils.export_format(
                    report_type=report,
                    company=comp,
                    filename=f"{comp}_{report}_{filename}"
                )
                logger.info(f"Exported data for {comp} and {report}...")
            except Exception as e:
                logger.critical(f"Exporting Data for {comp} and {report} Failed: {e}")

            try:
                busy_utils.return_to_busy_home(esc=3)
                time.sleep(3)
                logger.info(f"Back to Busy home for {comp} and {report}...")
            except Exception as e:
                logger.critical(f"Return to home failed for {comp} and {report}: {e}")

        try:
            time.sleep(4)
            export_busy_reports.select_masters()
            export_busy_reports.select_accounts()
            busy_utils.export_format(
                report_type="master_accounts",
                company=comp,
                filename = f"{comp}_master_accounts_{from_date_str} to {to_date_str}.xlsx"
            )
            busy_utils.return_to_busy_home(esc=6)
            time.sleep(5)
            logger.info(f"Master Accounts for {comp} generated successfully...")
        except Exception as e:
            logger.critical(f"Master Accounts export failed for {comp}: {e}")

        try:
            export_busy_reports.select_masters()
            export_busy_reports.select_items()
            busy_utils.export_format(
                report_type="items",
                company=comp,
                filename = f"{comp}_items_{from_date_str} to {to_date_str}.xlsx"
            )
            logger.info(f"Items Data for {comp} generated successfully...")
            busy_utils.return_to_busy_home(esc=5)
        except Exception as e:
            logger.critical(f"Items export failed for {comp}: {e}")

        try:
            busy_utils.change_company()
            time.sleep(5)
            pg.press('enter')
            logger.info(f"Moved to company page after {comp}...")
        except Exception as e:
            logger.critical(f"Failed to change company after {comp}: {e}")

    # --- Quit Busy after all processing ---
    time.sleep(2)
    busy_utils.find_img(img='busy/images/quit_at_login.png')
    pg.click()
    time.sleep(5)
    pg.press('e')
    pg.press('enter')
    logger.info("Quit Busy Successfully!")



def exporting_stock(start_date:str , end_date:str, filename:str):

    busy_utils.open_busy()
    
    for comp in companies:
        if comp.strip().lower() == 'comp0022':
            logger.info(f"Skipping {comp} as it's excluded from this run.")
            continue


        busy_utils.company_selection(comp_code = comp)
        # change financial year comming

        
        try:
            busy_utils.busy_login(username= os.getenv('BUSY_USERNAME'),
                            password= os.getenv('BUSY_PASSWORD'))
            logger.info(f"Logged into Busy of {comp} successfully...")
            pg.press('enter')
        except Exception as e:
            logger.critical(f"Logging into Busy of {comp} Failed! : {e}")
        
        for rep_func, report in zip(stock_dict['trans_list'], stock_dict['reports']):
            export_busy_reports.transaction_report_selection(report= rep_func)

            startdate_str = datetime.strptime(start_date, '%Y-%m-%d').strftime("%d-%m-%Y")
            todate_str = datetime.strptime(end_date, '%Y-%m-%d').strftime("%d-%m-%Y")
            try:
                export_busy_reports.stock_list_rm(report= report, 
                                start_date= startdate_str, 
                                end_date= todate_str)
                logger.info(f"Generated data for {comp} and {report} to export successfully...")
            except Exception as e:
                logger.critical(f"Data Generation for {comp} and {report} Failed! : {e}")

            try:
                busy_utils.export_format(report_type = report, company = comp, 
                                        filename= f"{comp}_{report}_{filename}")
                logger.info(f"Exported data for {comp} and {report} successfully...")
            except Exception as e:
                logger.critical(f"Exporting Data for {comp} and {report} Failed! : {e}")

            try:
                busy_utils.return_to_busy_home(esc=3)
                time.sleep(5)

                logger.info(f"Report Generated for {comp} and {report} successfully and back to busy home...")
            except Exception as e:
                logger.critical(f"Failed to go back busy home! : {e}")

        try:    
            busy_utils.change_company()
            time.sleep(5)
            pg.press('enter')
            logger.info(f"Successfully came to company page after {comp} page...")
        except Exception as e:
            logger.critical(f"Failed to go to company page! : {e}")

    time.sleep(2)

    busy_utils.find_img(img='busy/images/quit_at_login.png')
    pg.click()
    time.sleep(5)
    pg.press('e')   
    pg.press('enter')
    logger.info("Quit Busy Successfully!")

    # if send_email:
    #     receivers = ['shilpa@kaybeeexports.com', 'yerunkar.pradnya@kaybeeexports.com', 'sayali@kaybeeexports.com', 'hitesh@kaybeeexports.com']
    #     cc = ['s.gaurav@kaybeeexports.com', 'danish@kaybeeexports.com']
    #     attachment_path = glob.glob("E:\\automated_busy_downloads\\" + f"**\\*sales*{filename}.xlsx", recursive=True)

    #     subj_sales = f"KB Companies ['Sales, Sales Voucher and Sales Order'] data of {todate_str}"
    #     body_sales = f"Kindly find the attached 'Sales, Sales Voucher and Sales Order' data of {companies} from {startdate_str} to {todate_str}" 
    #     attachment_path_sales = []
    #     for file in attachment_path:
    #         if 'sale' in file:
    #             attachment_path_sales.append(file) 
    #     if len(attachment_path_sales) != 0:
    #         try:
    #             email.email_send(reciever=receivers, cc = cc,
    #                             subject= subj_sales, 
    #                             contents= body_sales, 
    #                             attachemnts= attachment_path_sales)
    #             logger.info("Attachments (All Sales) emailed successfully... ")
    #         except Exception as e:
    #             logger.critical(f"Failed to email the attachment for (All Sales)! : {e}")
    #     else:
    #         logger.critical("No data for (All Sales) exported today")


    #     subj_sales_order = f"KBBIO Sales Order of {todate_str}"
    #     attachment_path_sales_order = fr"E:\automated_busy_downloads\comp0005\sales_order\comp0005_sales_order_{filename}.xlsx"
    #     body_sales_order = f"Kinldy find the Sales Order of {todate_str}"
    #     if attachment_path_sales_order:
    #         try:
    #             email.email_send(reciever="rajani@kaybeebio.com", cc = ["s.gaurav@kaybeeexports.com", "pranjal@kaybeebio.com"],
    #                             subject= subj_sales_order, 
    #                             contents= body_sales_order, 
    #                             attachemnts= attachment_path_sales_order)
    #             logger.info("Sales Order emailed successfully... ")
    #         except Exception as e:
    #             logger.critical(f"Failed to email the attachment for Sales Order! : {e}")
    #     else:
    #         logger.critical("No data for Sales_Order exported today")
    # else:
    #     logger.info(f"Busy Sales email not sent as per the argument given.")



def uk_kb_veg(start_date:str , end_date:str, filename:str):
    busy_utils.open_busy()
    time.sleep(1)
    pg.press('enter')