import unittest
from datetime import timedelta
from model import *

class TestWasteGrid(unittest.TestCase):
    def setUp(self): self.f,self.l,self.b,self.r=seed()
    def test_balanced(self):
        self.assertEqual(mass_balance(self.f),0)
        self.assertTrue((self.f.select_dtypes("number").drop(columns=["lat","lon"])>=0).all().all())
    def test_categories_and_radioactive(self):
        self.assertEqual(len(CATEGORIES),26)
        self.assertNotIn("Radioactive & nuclear waste",set(self.f.category))
        self.assertNotIn("Radioactive & nuclear waste",set(self.r.category))
        self.assertTrue(set(self.l.category).issubset(TRADABLE))
    def test_trade(self):
        l=self.l.iloc[0]; b=self.b[self.b.category==l.category].iloc[0]
        q=transact(self.l,self.b,l.lot,b.buyer,1.0)
        self.assertAlmostEqual(self.l.iloc[0].available_t,l.available_t-1)
        self.assertAlmostEqual(self.b.loc[self.b.buyer==b.buyer,"capacity_t"].iloc[0],b.capacity_t-1)
        self.assertEqual(q["gmv"],l.price_inr_t)
        self.assertAlmostEqual(q["commission"],q["gmv"]*.03,places=2)
        self.assertIn("unverified",q["status"])
        self.assertEqual(mass_balance(self.f),0)
    def test_invalid_trade(self):
        l=self.l.iloc[0]; b=self.b[self.b.category!=l.category].iloc[0]
        with self.assertRaises(ValueError): transact(self.l,self.b,l.lot,b.buyer,1)
        b=self.b[self.b.category==l.category].iloc[0]
        with self.assertRaises(ValueError): transact(self.l,self.b,l.lot,b.buyer,1e6)
        self.assertFalse(valid_trade("Chemical & hazardous waste","Clean, segregated"))
        self.assertFalse(valid_trade("Plastic","Unknown"))
    def test_list(self):
        d=add_listing(self.l,"Odisha","Berhampur","Demo","Manufacturing","Paper & cardboard","Clean, segregated",2,100)
        self.assertEqual(len(d),len(self.l)+1)
        self.assertEqual(d.iloc[-1].available_t,2)
        with self.assertRaises(ValueError): add_listing(self.l,"Odisha","Berhampur","Demo","Manufacturing","Biomedical waste","Clean, segregated",2,100)
    def test_storage(self):
        row=self.r.iloc[0].copy()
        row.next_due=(TODAY-timedelta(days=1)).isoformat()
        row.quantity_t=row.capacity_t
        status,reason,days,util=storage_alert(row)
        self.assertEqual(status,"Action required")
        self.assertIn("Inspection overdue",reason)
        self.assertIn("Capacity reached/exceeded",reason)
        self.assertEqual(days,-1)
        self.assertEqual(util,100)
    def test_inspection(self):
        row=self.r.iloc[0].copy()
        inspect(self.r,row.lot,TODAY,"Evidence logged")
        updated=self.r.iloc[0]
        self.assertEqual(updated.next_due,(TODAY+timedelta(days=int(row.interval_days))).isoformat())
        self.assertEqual(updated.inspection_status,"Evidence logged")
        self.assertEqual(updated.permit_status,row.permit_status)
        with self.assertRaises(ValueError): inspect(self.r,row.lot,TODAY+timedelta(days=1),"Evidence logged")
    def test_filter(self):
        x=scope(self.f,"Odisha","Berhampur","Plastic")
        self.assertEqual(len(x),1)
        self.assertEqual(mass_balance(x),0)
    def test_quote(self):
        q=quote(2,10000,3,650)
        self.assertEqual(q["buyer_total"],21900)
        self.assertEqual(q["commission"],600)
        self.assertEqual(q["seller_total"],20000)

if __name__=="__main__": unittest.main()
