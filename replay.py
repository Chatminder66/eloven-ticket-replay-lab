"""Offline demo of ticket creation under retries. Python 3.10+."""
from dataclasses import dataclass
from collections import Counter


@dataclass(frozen=True)
class Event:
    mailbox: str
    message_id: str
    route: str
    lose_receipt: bool = False


class Receiver:
    """Stand-in for a ticket API with an atomic unique external reference."""
    def __init__(self):
        self.tickets = {}

    def deliver(self, event):
        if not all(isinstance(s, str) and s.strip() for s in
                   (event.mailbox, event.message_id)):
            return 'review: missing key'
        if event.route not in ('billing', 'technical', 'sales'):
            return 'review: unknown route'
        key = (event.mailbox, event.message_id)
        if key in self.tickets:
            if self.tickets[key] != event.route:
                return 'review: route changed'
            return 'duplicate'
        self.tickets[key] = event.route
        if event.lose_receipt:
            raise TimeoutError('Ticket created but receipt lost')
        return 'created'


def replay(events):
    receiver = Receiver()
    actions = []
    for event in events:
        try:
            actions.append(receiver.deliver(event))
        except TimeoutError:
            actions.append('timeout after write')
    return receiver.tickets, actions


DEMO = [
    Event('help', 'm1', 'billing', True),
    Event('help', 'm1', 'billing'),
    Event('help', 'm1', 'technical'),
    Event('help', 'm2', 'technical'),
    Event('sales', 'm1', 'sales'),
    Event('help', '', 'sales'),
    Event('help', 'm3', 'unknown'),
]


if __name__ == '__main__':
    tickets, actions = replay(DEMO)
    for i, (event, result) in enumerate(zip(DEMO, actions), 1):
        print(f'{i}  {event.mailbox:6}  {event.message_id or "-":3}  '
              f'{event.route:10}  {result}')
    print(f'{len(tickets)} stored tickets from {len(actions)} deliveries')
    print(dict(Counter(actions)))
