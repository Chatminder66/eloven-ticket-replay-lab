import unittest
from replay import DEMO, Event, replay, Receiver


class ReplayTests(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(replay([Event('a','1','sales')]),
                         ({('a','1'): 'sales'}, ['created']))

    def test_retry_after_timeout(self):
        tickets, log = replay(DEMO[:2])
        self.assertEqual(len(tickets), 1)
        self.assertEqual(log, ['timeout after write', 'duplicate'])

    def test_reclassification_does_not_overwrite(self):
        tickets, log = replay(DEMO[:3])
        self.assertEqual(tickets, {('help','m1'): 'billing'})
        self.assertEqual(log[-1], 'review: route changed')

    def test_separate_deliveries(self):
        self.assertEqual(len(replay(DEMO[:5])[0]), 3)

    def test_same_id_other_mailbox(self):
        self.assertEqual(len(replay([DEMO[1], DEMO[4]])[0]), 2)

    def test_missing_key(self):
        for value in ('', ' ', None):
            for e in [Event(value,'1','sales'), Event('a',value,'sales')]:
                self.assertEqual(replay([e]), ({}, ['review: missing key']))

    def test_bad_route_can_be_corrected(self):
        tickets, log = replay([DEMO[-1], Event('help','m3','billing')])
        self.assertEqual(log, ['review: unknown route', 'created'])
        self.assertEqual(len(tickets), 1)

    def test_replay_storm(self):
        tickets, log = replay([DEMO[1]] * 100)
        self.assertEqual((len(tickets), log.count('duplicate')), (1, 99))

    def test_worker_restart_same_receiver(self):
        remote = Receiver()
        with self.assertRaises(TimeoutError):
            remote.deliver(DEMO[0])
        self.assertEqual(remote.deliver(DEMO[1]), 'duplicate')
        self.assertEqual(len(remote.tickets), 1)


if __name__ == '__main__':
    unittest.main()
