import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import requests
from labs.basics import factorial_sum, bmi, combinations
from labs.geometry import snowflake, grid, read_trajectory
from labs.statistics import estimate_pi
from labs.excel_report import clean, sample_rows, normalize
from labs.dashboard import sales_data, summarize
from labs.crawler import parse_page, BookCrawler
from labs.doc_agent import summarize as abstract, inspect_document
from labs.text_analysis import word_counts
from labs.common import DATA


class Foundations(unittest.TestCase):
    def test_factorials(self):
        self.assertEqual(factorial_sum(10),4037913)
        self.assertEqual(factorial_sum(0),0)
        for n in [-1,1.2,True]:
            with self.subTest(n=n),self.assertRaises(ValueError):factorial_sum(n)

    def test_bmi(self):
        self.assertAlmostEqual(bmi(1.75,68),22.20408163265)
        for height in [0,-1,float('nan')]:
            with self.subTest(height=height),self.assertRaises(ValueError):bmi(height,68)

    def test_permutations(self):
        numbers=combinations();self.assertEqual(len(set(numbers)),24)
        self.assertTrue(all(len(set(str(n)))==3 for n in numbers))

    def test_snowflake_formula_and_closure(self):
        for n in range(6):
            p=snowflake(n);self.assertEqual(len(p.segments),3*4**n)
            length=sum(math.dist(a,b) for a,b,_ in p.segments)
            self.assertAlmostEqual(length,900*(4/3)**n,places=7)
            self.assertLess(math.hypot(p.x,p.y),1e-8)

    def test_grid_shape(self):
        lines=grid(3,2,1).splitlines();self.assertEqual(len(lines),7)
        self.assertTrue(all(len(row)==10 for row in lines));self.assertEqual(lines[0].count('+'),4)
        with self.assertRaises(ValueError):grid(0)

    def test_fractal_area(self):
        from labs.fractals import sierpinski
        def area(vertices):
            return abs(sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(vertices,vertices[1:]+vertices[:1])))/2
        initial=math.sqrt(3)/4*300**2
        for order in range(5):
            pen=snowflake(order);polygon=[a for a,b,c in pen.segments]
            self.assertAlmostEqual(area(polygon),initial*(8/5-3/5*(4/9)**order),places=6)
            triangles=sierpinski(order);self.assertEqual(len(triangles),3**order)
            self.assertAlmostEqual(sum(area(list(t)) for t in triangles)/initial,(3/4)**order)

    def test_trajectory_validation(self):
        p=read_trajectory(DATA/'trajectory.txt');self.assertEqual(len(p.segments),5)
        self.assertLess(math.hypot(p.x,p.y),1e-8)
        for content in ['1,1,90,1,0','1,1,90,2,0,0','nan,1,90,1,0,0','']:
            with tempfile.TemporaryDirectory() as tmp:
                f=Path(tmp)/'data.txt';f.write_text(content)
                with self.subTest(content=content),self.assertRaises(ValueError):read_trajectory(f)

    def test_pi_reproducible(self):
        self.assertEqual(estimate_pi(1000),estimate_pi(1000))
        self.assertLess(abs(estimate_pi(20000)[2]-math.pi),.06)
        with self.assertRaises(ValueError):estimate_pi(0)


class DataProcessing(unittest.TestCase):
    def test_container_features(self):
        from labs.containers import is_hashable,ordered_unique
        self.assertFalse(is_hashable((1,[2])))
        self.assertTrue(is_hashable(((1,2),(3,4))))
        self.assertEqual(ordered_unique([3,1,3,2,1]),[3,1,2])
        self.assertEqual(ordered_unique([[1],[1],[2]]),[[1],[2]])
    def test_excel_accounting(self):
        valid,issues=clean(sample_rows())
        self.assertEqual(len(valid)+len(issues),16)
        self.assertNotIn('O02',[r[0] for r in valid])
        monthly=[r for r in valid if r[1].startswith('2026-11')]
        self.assertEqual(len(monthly),7)
        self.assertEqual(float(sum(r[4]*r[5] for r in monthly)),289.0)

    def test_excel_normalization(self):
        rows=sample_rows();self.assertEqual(normalize(rows[0]),normalize(rows[8]))
        for q in ['NaN','Infinity','1.5']:
            bad=rows[0].copy();bad[4]=q
            with self.subTest(q=q),self.assertRaises(ValueError):normalize(bad)

    def test_dashboard_filter_accounting(self):
        rows=sales_data();all_summary=summarize(rows)
        left=summarize([r for r in rows if r['store']=='东区店'])
        right=summarize([r for r in rows if r['store']=='西区店'])
        self.assertEqual(left['orders']+right['orders'],all_summary['orders'])
        self.assertAlmostEqual(left['revenue']+right['revenue'],all_summary['revenue'])
        self.assertEqual(summarize([])['margin'],0)

    def test_segmentation(self):
        counts=word_counts('设备预约，设备预约。预约冲突！')
        self.assertEqual(counts['设备预约'],2);self.assertEqual(counts['预约冲突'],1)

    def test_abstract_is_extract(self):
        text='设备预约系统记录预约人。设备维护应更新维修工单。'
        result=abstract(text);self.assertTrue(result);self.assertTrue(all(s in text for s in result))
        self.assertEqual(abstract(''),[])
        self.assertEqual(abstract('# 标题\n唯一的正文句子。'),['唯一的正文句子。'])

    def test_bad_document(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'empty.txt';f.write_text('')
            with self.assertRaises(ValueError):inspect_document(f)


class CrawlerBehavior(unittest.TestCase):
    def test_card_alignment(self):
        text=(DATA/'book-site/index.html').read_text(encoding='utf-8')
        rows,nxt,issues=parse_page(text,'http://localhost:8000/index.html')
        self.assertEqual(rows[2]['author'],'未知作者');self.assertEqual(rows[1]['author'],'陈同学')
        self.assertEqual(rows[0]['url'],'http://localhost:8000/books/python.html')
        self.assertTrue(nxt.endswith('/pages/page2.html'))

    def test_cycle_and_dedup(self):
        c=BookCrawler('http://localhost/index.html')
        def mock_fetch(url):
            return (DATA/'book-site'/url.removeprefix('http://localhost/')).read_text(encoding='utf-8')
        with patch.object(c,'fetch',side_effect=mock_fetch):rows=c.crawl()
        self.assertEqual(len(rows),6);self.assertTrue(any('循环' in x for x in c.events))
        self.assertTrue(any('重复' in x for x in c.events));self.assertTrue(any('缺少' in x for x in c.events))

    def test_robots_deny(self):
        c=BookCrawler('http://localhost/private/index.html')
        with patch.object(c,'fetch',return_value='User-agent: *\nDisallow: /private/') as f:
            self.assertEqual(c.crawl(),[]);self.assertEqual(f.call_count,1)

    def test_cross_origin_stop(self):
        c=BookCrawler('http://localhost/index.html')
        with patch.object(c,'fetch',side_effect=['User-agent: *\nAllow: /','<a class="next" href="https://example.com/">next</a>']):
            self.assertEqual(c.crawl(),[])
        self.assertTrue(any('跨域' in e for e in c.events))

    def test_timeout_retry_limit(self):
        c=BookCrawler('http://localhost/index.html')
        with patch.object(c.session,'get',side_effect=requests.Timeout),patch('labs.crawler.time.sleep'):
            with self.assertRaises(requests.Timeout):c.fetch(c.start)
        self.assertEqual(len(c.events),4)


if __name__=='__main__':unittest.main()
