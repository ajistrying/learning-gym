"""Welcome emails for new workspace sign-ups.

Written two years ago "so we can add SMS, push and Slack later" and "in case we switch to Jinja".
None of that happened. There is one channel, one template engine and one caller, which always
uses the defaults. Every bug fix now means reading four classes to change one line.

TODO (see lesson.md): delete the abstractions nobody uses; keep one plain function. Then skip
unsubscribed users.
"""
from abc import ABC, abstractmethod

WELCOME_SUBJECT = "Welcome, {name}!"
WELCOME_BODY = "Hi {name}, your {plan} workspace is ready."


class NotificationChannel(ABC):
    @abstractmethod
    def deliver(self, recipient, subject, body, options=None): ...

    def before_send(self, message):   # hook for future channels; never overridden
        return message

    def after_send(self, message):    # hook for future channels; never overridden
        pass


class EmailChannel(NotificationChannel):
    def __init__(self, outbox):
        self.outbox = outbox

    def deliver(self, recipient, subject, body, options=None):
        options = options or {}       # no option has ever been defined
        message = self.before_send({"to": recipient, "subject": subject, "body": body})
        self.outbox.append(message)
        self.after_send(message)


class ChannelFactory:
    _registry = {"email": EmailChannel}

    @classmethod
    def register(cls, name, channel_cls):
        cls._registry[name] = channel_cls

    @classmethod
    def create(cls, name, **kwargs):
        return cls._registry[name](**kwargs)


class TemplateEngine:
    def __init__(self, renderer=None):
        self.renderer = renderer or (lambda template, context: template.format(**context))

    def render(self, template, context):
        return self.renderer(template, context)


def send_welcome(user, outbox, channel="email", engine=None, options=None):
    engine = engine or TemplateEngine()
    sender = ChannelFactory.create(channel, outbox=outbox)
    subject = engine.render(WELCOME_SUBJECT, user)
    sender.deliver(user["email"], subject, engine.render(WELCOME_BODY, user), options)
