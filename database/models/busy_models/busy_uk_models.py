
from database.models.base  import  KBEBase
from sqlalchemy import Column, Integer, String, BigInteger, Float, DateTime, func,Date




class UKPurchase(KBEBase):
    __tablename__ = 'busyuk_purchase'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False)
    voucher_no = Column(String(50), nullable=False)  # <-- Added length
    particulars = Column(String(100), nullable=False)
    gst_no = Column(String(20), nullable=True)
    item_details = Column(String(100), nullable=False)
    main_qty = Column(Float, nullable=False)
    main_unit = Column(String(20), nullable=False)
    main_price = Column(Float, nullable=False)
    alt_qty = Column(Float, nullable=False)
    alt_unit = Column(String(20), nullable=False)
    alt_price = Column(Float, nullable=False)
    amount = Column(Float, nullable=False)
    freight_rate = Column(Float, nullable=False)
    awb_no = Column(String(50), nullable=True)
    po_no = Column(String(50), nullable=True)
    narration = Column(String(255), nullable=True)
    hm_clearing_charges = Column(Float, nullable=False)
    created_at = Column(DateTime, server_default=func.now())




class UKPurchaseOrder(KBEBase):
    __tablename__ = 'busyuk_purchase_orders'

    id = Column(Integer, primary_key=True, autoincrement=True)  # optional internal ID
    date = Column(Date)
    voucher_no = Column(String(50), nullable=False)
    account_group = Column(String(50), nullable=True)
    particulars = Column(String(250), nullable=False)
    item_details = Column(String(250), nullable=False)
    main_qty = Column(Float,nullable=False)
    main_unit = Column(String(50), nullable=False)
    main_price = Column(Float,nullable=False)
    alt_qty = Column(Float,nullable=False)
    alt_unit = Column(String(50), nullable=False)
    alt_price = Column(Float,nullable=False)
    amount = Column(Float,nullable=False)
    created_at = Column(DateTime, server_default=func.now())



class UKItems(KBEBase):
    __tablename__ = 'busyuk_items'

    id = Column(Integer, primary_key= True, autoincrement= True, index= True)
    name = Column(String(255),index= True)
    alias = Column(String(100), nullable= True)
    parent_group = Column(String(255), nullable= True)
    shelf_life_days = Column(Float,nullable=True)
    unit = Column(String(30), nullable= False)
    con_factor = Column(Float,nullable=True)
    con_type = Column(String(50), nullable= False)
    created_at = Column(DateTime, server_default=func.now())
