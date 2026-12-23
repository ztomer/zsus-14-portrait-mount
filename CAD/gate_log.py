"""One line per check: OK or FAIL. A planted case is a part broken on purpose: it is right when the check refuses it."""


class Gates:
    def __init__(self, title):
        self.title, self.fails = title, []

    def __call__(self, ok, msg, planted=False):
        good = bool(ok) != planted
        print(f"{'OK  ' if good else 'FAIL'} {'planted, refused: ' if planted else ''}{msg}", flush=True)
        if not good:
            self.fails.append(msg)

    def done(self):
        print(f"{self.title} " + ("passed" if not self.fails else f"failed: {self.fails}"))
        return bool(self.fails)
