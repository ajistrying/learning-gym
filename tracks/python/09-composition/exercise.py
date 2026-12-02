# Working, but every new combination needs another subclass. Refactor to composition.


class Notifier:
    def __init__(self):
        self.sent = []

    def send(self, to, message):
        raise NotImplementedError


class EmailNotifier(Notifier):
    def send(self, to, message):
        out = f"email:{to}:{message}"
        self.sent.append(out)
        return out


class SMSNotifier(Notifier):
    def send(self, to, message):
        out = f"sms:{to}:{message[:20]}"
        self.sent.append(out)
        return out


class UppercaseEmailNotifier(EmailNotifier):
    def send(self, to, message):
        return super().send(to, message.upper())


class UppercaseSMSNotifier(SMSNotifier):
    def send(self, to, message):
        return super().send(to, message.upper())


class SignedEmailNotifier(EmailNotifier):
    def __init__(self, signature):
        super().__init__()
        self.signature = signature

    def send(self, to, message):
        return super().send(to, f"{message} -- {self.signature}")


class SignedUppercaseSMSNotifier(UppercaseSMSNotifier):
    def __init__(self, signature):
        super().__init__()
        self.signature = signature

    def send(self, to, message):
        return super().send(to, f"{message} -- {self.signature}")
