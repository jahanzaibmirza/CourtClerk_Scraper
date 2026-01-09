import csv
import requests
import usaddress
import scrapy
from datetime import datetime

class CourtScriptSpider(scrapy.Spider):
    name = "court_script"

    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9,ur;q=0.8',
        'priority': 'u=0, i',
        'referer': 'https://www.courtclerk.org/records-search/case-number-search/',
        'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
        # 'cookie': 'AspxAutoDetectCookieSupport=1; SSESS0d0ca73be19c34ffedd185e19bd2f961=42eb1mntaovf4e5i4nhek33grd; _ga=GA1.1.378324054.1767599847; cf_clearance=83Yjh8r_J01UJbp6zeUq9zdWlshprZ81jtIgLgWJ6LY-1767599898-1.2.1.1-XlybQ5GWmfI2aFjLHfAzNoM7gASr2nKTOho53kQN_OrKiSofWVP8VF4o4hADeTIhAGMYFVMyW1vD_acch4I8vmJBCr_gCmYFMmR255FjruhKSOvutwLJa0NiSHE11nHYmjv4bJeLNfwDRbgDU.e37NrGTPbUc.2VpNG9T1B4ICuFgO1bOsTVBdm2c.SnxPdJhH9R6KTGdjGFLunTzgLpNuwToUyl2M75GYXcY8fWaWs; _ga_5HYVF6QVWW=GS2.1.s1767599846$o1$g1$t1767600501$j51$l0$h0',
    }

    custom_settings = {'ROBOTSTXT_OBEY': False,
                       'RETRY_TIMES': 5,
                       'DOWNLOAD_DELAY': 0.5,
                       'CONCURRENT_REQUESTS': 1,
                       'HTTPERROR_ALLOW_ALL': True,
                       'FEED_URI': f'outputs/Wedge_Data_{datetime.now().strftime("%d_%b_%Y_%H_%M_%S")}.csv',
                       'FEED_FORMAT': 'csv',
                       'FEED_EXPORT_ENCODING': 'utf-8',
                       'FEED_EXPORT_FIELDS': [
                           'Case No.','File Date','Parcel no','Owner',
                           'First Name','Last Name','Property Address','Property City','Property State',
                           'Property Zip','Mail Address','Mail City','Mail State','Mail Zip',
                           'Total tax','Delq Yr','Pmt Plan','Foreclosure','Land Use','Last Transfer Date',
                           'Last Sale Amount','Deed','Link', ]}
    def read_file(self):
        with open(f'input/ids_list.csv','r')as rfile:
            data=list(csv.DictReader(rfile))
            return data

    def start_requests(self):
        read_input_file= self.read_file()
        for each_row in read_input_file:
            each_id=each_row.get('id')
            url=f'https://www.courtclerk.org/data/case_summary.php?toggle=on&court%5BCCV%5D=on&court%5BCCR%5D=on&court%5BMCV%5D=on&court%5BMCR%5D=on&court%5BCDR%5D=on&court%5BCOA%5D=on&casenumber={each_id}&validate_case_number=1'
            yield scrapy.Request(url= url, headers=self.headers, callback=self.parse,
                                 meta={'each_id':each_id})
    def parse(self, response):
        case_type= response.xpath("//td[contains(text(),'Case Type:')]/following-sibling::td//text()").get('').strip()
        if 'FORECLOSURE' in case_type:
            Search_Id= response.meta.get('each_id', '')
            Case_Type=case_type
            Parcel_ID= response.xpath("//td[contains(text(),'Parcel ID:')]/following-sibling::td//text()").get('').strip()
            Filed_Date= response.xpath("//td[contains(text(),'Filed Date:')]/following-sibling::td//text()").get('').strip()
            Case_Number= response.xpath("//td[contains(text(),'Case Number:')]/following-sibling::td//text()").get('').strip()
            headers = {
                'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
                'accept-language': 'en-US,en;q=0.9,ur;q=0.8',
                'priority': 'u=0, i',
                'referer': 'https://wedge.hcauditor.org/',
                'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Windows"',
                'sec-fetch-dest': 'document',
                'sec-fetch-mode': 'navigate',
                'sec-fetch-site': 'same-origin',
                'sec-fetch-user': '?1',
                'upgrade-insecure-requests': '1',
                'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
                # 'cookie': 'ASP.NET_SessionId=rmgoxl1fbkp1npftmrc23pfw',
            }
            url=f'https://wedge.hcauditor.org/view/re/{Parcel_ID}/2025/summary'
            yield scrapy.Request(url=url, headers=headers, callback=self.website2,
                                 meta={'Parcel_ID': Parcel_ID,
                                       'Search_Id': Search_Id,
                                       'Case_Type': Case_Type,
                                       'Filed_Date': Filed_Date,
                                       'Case_Number':Case_Number})
    def website2(self, response):
        item= dict()
        item['Case No.']=response.meta.get('Case_Number','').replace(' ','-')
        item['File Date']=response.meta.get('Filed_Date','')
        item['Parcel no']= response.meta.get('Parcel_ID','')
        parcel_id= response.meta.get('Parcel_ID','')
        owner= response.xpath("//div[contains(text(),'Owner Name and Address')]/following-sibling::div[1]/text()").get('').strip()
        name = owner.split('\n', 1) if owner else []
        item['Owner']= name[0].strip() if len(name) > 0 else ''
        comp_name = name[0].strip() if len(name) > 0 else ''
        comp_name = "".join(comp_name)
        comp_name1= comp_name.split(' ')
        item['First Name'] = comp_name1[0] if len(comp_name1) > 0 else ''
        item['Last Name'] = comp_name1[1] if len(comp_name1) > 1 else ''
        item['Property Address']= response.xpath("//span[contains(text(),'Address')]//following::text()[1]").get('').strip()
        item['Property City']=''
        item['Property State']=''
        item['Property Zip']=''

        item['Mail Address'] = ''
        item['Mail City'] = ''
        item['Mail State'] = ''
        item['Mail Zip'] = ''

        if len(name) > 1:
            compaddress = name[1].strip()
            parsed, address_type = usaddress.tag(compaddress)
            street_parts = [
                parsed.get('AddressNumber', ''),
                parsed.get('StreetNamePreDirectional', ''),
                parsed.get('StreetName', ''),
                parsed.get('StreetNamePostType', ''),
                parsed.get('OccupancyType', ''),
                parsed.get('OccupancyIdentifier', '')]
            item['Mail Address'] = ' '.join(p for p in street_parts if p).strip()
            item['Mail City'] = parsed.get('PlaceName', '')
            item['Mail State'] = parsed.get('StateName', '')
            item['Mail Zip'] = parsed.get('ZipCode', '')

        item['Total tax']= response.xpath("//div[contains(text(),'Total Tax')]//following-sibling::div[1]/text()").get('').strip()
        item['Foreclosure']= response.xpath('//td[contains(text(),"Foreclosure")]//following-sibling::td[1]/text()').get('').strip()
        item['Land Use']= response.xpath("//div[contains(text(),'Auditor Land Use')]//following-sibling::div[1]/text()").get('').strip()
        item['Last Transfer Date']= response.xpath("//td[contains(text(),'Last Transfer Date')]//following-sibling::td[1]/text()").get('').strip()
        item['Last Sale Amount']= response.xpath("//td[contains(text(),'Last Sale Amount')]//following-sibling::td[1]/text()").get('').strip()
        item['Deed']= response.xpath("//td[contains(text(),'Deed Type')]//following-sibling::td[1]/text()").get('').strip()
        item['Link']= response.url
        url = f"https://wedge.hcauditor.org/view/re/{parcel_id}/2025/payment_details"
        headers = {
            'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
            'accept-language': 'en-US,en;q=0.9,ur;q=0.8',
            'priority': 'u=0, i',
            'referer': 'https://wedge.hcauditor.org/view/re/2270A03000800/2025/summary',
            'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'document',
            'sec-fetch-mode': 'navigate',
            'sec-fetch-site': 'same-origin',
            'sec-fetch-user': '?1',
            'upgrade-insecure-requests': '1',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
            # 'Cookie': 'ASP.NET_SessionId=rmgoxl1fbkp1npftmrc23pfw'
        }
        response = requests.request("GET", url, headers=headers)
        sel=scrapy.Selector(text=response.text)
        item['Delq Yr']=sel.xpath("//td[contains(text(),'Delinquent Payment Plan')]//following-sibling::td[1]/text()").get('').strip()
        item['Pmt Plan']=sel.xpath("//td[contains(text(),'Certified Delinquent Year')]//following-sibling::td[1]/text()").get('').strip()
        yield item
