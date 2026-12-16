import datetime as dt
import unittest
import xml.etree.ElementTree as ET

from update_profile import Calendar, arcade, safe, select


def repo(name, private=False, **extra):
    return dict(name=name, private=private, owner={'login':'example'}, pushed_at='2026-12-01', **extra)


class PublicProfileTests(unittest.TestCase):
    def test_private_and_foreign_repositories_cannot_enter_pinned_selection(self):
        repos = [repo('public'), repo('secret',private=True), dict(repo('foreign'),owner={'login':'someone-else'})]
        chosen,pinned,public = select(repos,['secret','foreign','public'],'example')
        self.assertEqual([r['name'] for r in chosen],['public'])
        self.assertTrue(pinned)
        self.assertEqual([r['name'] for r in public],['public'])

    def test_recent_fallback_excludes_forks_archives_and_profile(self):
        repos = [repo('example'),repo('fork',fork=True),repo('old',archived=True),repo('live')]
        chosen,pinned,_ = select(repos,[], 'example')
        self.assertEqual([r['name'] for r in chosen],['live'])
        self.assertFalse(pinned)

    def test_escaping_and_contact_redaction(self):
        result = safe('<script> contact@example.com +91 98765 43210')
        self.assertNotIn('<script>',result)
        self.assertNotIn('contact@example.com',result)
        self.assertNotIn('98765',result)

    def test_calendar_uses_dates_not_html_table_order(self):
        calendar = Calendar()
        calendar.feed('<td data-level="3" data-date="2026-12-01"></td><td data-date="2026-01-01" data-level="0"></td>')
        self.assertEqual(calendar.days[dt.date(2026,12,1)],3)
        self.assertEqual(calendar.days[dt.date(2026,1,1)],0)

    def test_invalid_calendar_does_not_generate_misleading_graph(self):
        with self.assertRaises(ValueError): arcade('<html>Rate limited</html>')

    def test_complete_calendar_produces_valid_svg_and_animation_timings(self):
        start=dt.date(2025,12,14)
        markup=''.join(f'<td data-date="{start+dt.timedelta(days=i)}" data-level="{i%5}"></td>' for i in range(366))
        root=ET.fromstring(arcade(markup))
        ns={'s':'http://www.w3.org/2000/svg'}
        self.assertEqual(len(root.findall('.//s:rect/s:title',ns)),366)
        for node in root.iter():
            if 'keyTimes' in node.attrib:
                times=[float(x) for x in node.attrib['keyTimes'].split(';')]
                self.assertEqual(times,sorted(times))
                self.assertEqual(times[0],0)
                self.assertEqual(times[-1],1)


if __name__ == '__main__': unittest.main()
