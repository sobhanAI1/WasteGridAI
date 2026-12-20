import io
import unittest
from imports import *

class ImportTests(unittest.TestCase):
    def setUp(self):
        self.o,self.b,self.r,self.s=seed_imports()
        self.bids=[]
        self.offer=next(x for x in self.o.itertuples() if x.mode=="Candidate" and x.evidence=="Demo screening complete")
        self.buyer=next(x for x in self.b.itertuples() if bid_allowed(self.offer,x))
    def test_seed_scope(self):
        self.assertEqual(len(self.o),24)
        self.assertEqual(len(self.b),24)
        self.assertEqual(len(self.r),6)
        self.assertEqual(len(self.s),3)
        self.assertTrue((reconcile(self.r).ledger_gap_t==0).all())
        self.assertNotIn("Radioactive / nuclear material",set(self.o.material))
    def test_fee_and_landed(self):
        q=landed_quote(10,400,80,50,5,5,1000,2)
        self.assertAlmostEqual(q["gmv_inr"],320000)
        self.assertAlmostEqual(q["platform_fee_inr"],6400)
        self.assertAlmostEqual(q["landed_total_inr"],398600)
        self.assertAlmostEqual(q["landed_inr_t"],39860)
    def test_bid_and_reserve(self):
        old=self.offer.available_t; oldd=self.buyer.demand_t
        x=submit_bid(self.o,self.b,self.bids,self.offer.offer,self.buyer.buyer,10,400)
        self.assertEqual(self.o.loc[self.o.offer==self.offer.offer,"available_t"].iloc[0],old)
        reserve_bid(self.o,self.b,self.bids,x["bid"])
        self.assertAlmostEqual(self.o.loc[self.o.offer==self.offer.offer,"available_t"].iloc[0],old-10)
        self.assertAlmostEqual(self.b.loc[self.b.buyer==self.buyer.buyer,"demand_t"].iloc[0],oldd-10)
        with self.assertRaises(ValueError): reserve_bid(self.o,self.b,self.bids,x["bid"])
    def test_restrictions(self):
        for x in self.o.itertuples():
            if x.mode!="Candidate" or x.evidence!="Demo screening complete":
                self.assertFalse(bid_allowed(x,self.buyer))
                with self.assertRaises(ValueError): submit_bid(self.o,self.b,self.bids,x.offer,self.buyer.buyer,1,100)
    def test_wrong_buyer(self):
        wrong=next(x for x in self.b.itertuples() if x.material!=self.offer.material)
        with self.assertRaises(ValueError): submit_bid(self.o,self.b,self.bids,self.offer.offer,wrong.buyer,1,100)
    def test_exceed_available(self):
        with self.assertRaises(ValueError): submit_bid(self.o,self.b,self.bids,self.offer.offer,self.buyer.buyer,1e6,100)
    def test_competing_reservation(self):
        qty=min(self.offer.available_t,self.buyer.demand_t)
        x=submit_bid(self.o,self.b,self.bids,self.offer.offer,self.buyer.buyer,qty,400)
        y=submit_bid(self.o,self.b,self.bids,self.offer.offer,self.buyer.buyer,qty,400)
        reserve_bid(self.o,self.b,self.bids,x["bid"])
        with self.assertRaises(ValueError): reserve_bid(self.o,self.b,self.bids,y["bid"])
    def test_receipt_balance(self):
        update_receipt(self.r,"INT-S01",100,70,10,5,5)
        d=reconcile(self.r)
        a=d[d.shipment=="INT-S01"].iloc[0]
        self.assertEqual(a.unresolved_t,10)
        self.assertEqual(a.ledger_gap_t,0)
        self.assertEqual(a.receipt_gap_t,20)
        with self.assertRaises(ValueError): update_receipt(self.r,"INT-S01",100,110,0,0,0)
        with self.assertRaises(ValueError): update_receipt(self.r,"INT-S06",1,0,0,0,0)
    def test_csv_provenance(self):
        csv="period,origin_country,hs_code,description,quantity,unit,value_usd,source_url\n2025-01,Japan,7204,Demo,5000,kg,1000,https://example.com\n"
        d=parse_trade_csv(io.StringIO(csv))
        self.assertEqual(d.quantity_t.iloc[0],5.)
        self.assertIn("not independently verified",d.provenance.iloc[0])
        with self.assertRaises(ValueError): parse_trade_csv(io.StringIO(csv+csv.splitlines()[1]+"\n"))
        with self.assertRaises(ValueError): parse_trade_csv(io.StringIO(csv.replace("7204","ABC")))
        with self.assertRaises(ValueError): parse_trade_csv(io.StringIO(csv.replace("5000","-10")))
    def test_invalid_quote(self):
        with self.assertRaises(ValueError): landed_quote(1,400,0,20,3,5,1000,2)
        with self.assertRaises(ValueError): landed_quote(1,400,80,-20,3,5,1000,2)
        with self.assertRaises(ValueError): landed_quote(float("inf"),400,80,20,3,5,1000,2)

if __name__=="__main__": unittest.main()
