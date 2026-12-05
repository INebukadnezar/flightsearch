import unittest
from datetime import date,timedelta
from urllib.parse import urlsplit,parse_qs
from discovery import discover,CITIES_URL
class DiscoveryTests(unittest.TestCase):
    def test_filter_sort_and_dedupe(self):
        start=date.today()+timedelta(days=1)
        date_str=start.isoformat()
        def row(code,price,stops=0):
            return dict(destination=code,price=price,departure_at=date_str,transfers=stops)
        def fetch(url):
            if url == CITIES_URL:
                return [dict(code=c,country_code=k,name=c) for c,k in [('SOF','BG'),('BER','DE'),('DXB','AE'),('ADB','TR')]]
            self.assertNotIn('destination',parse_qs(urlsplit(url).query))
            return dict(success=True,data=[row('BER',90),row('SOF',50),row('SOF',80),row('DXB',20),row('ADB',10),row('BER',30,1)])
        result=discover(fetch,'test','IST',start,start,direct=True,budget=100)
        self.assertEqual([(x['destination'],x['price']) for x in result['results']],[('SOF',50),('BER',90)])
    def test_no_token(self):
        with self.assertRaises(RuntimeError):
            discover(None,'','IST',date.today(),date.today())
    def test_provider_failure(self):
        def fetch(url):
            if url==CITIES_URL:return []
            return {'success':False}
        with self.assertRaises(RuntimeError):
            discover(fetch,'test','IST',date.today(),date.today())
if __name__=='__main__': unittest.main()
