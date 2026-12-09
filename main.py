import json, os, pathlib

MAX_CHARS = 200
SOURCE = "entry.txt"


class Courier:
    def __init__(self, base):
        self.base = pathlib.Path(base).resolve()
        self.out = pathlib.Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "out")
        self.tag = "dog-yelp-review"

    def fetch(self):
        data = (self.base / SOURCE).read_bytes()
        return data.decode("utf-8").strip()

    def inspect(self, line):
        words = len(line.split())
        if words < 1:
            return {"gate": False, "reason": "empty"}
        if len(line) > MAX_CHARS:
            return {"gate": False, "reason": "over limit", "size": len(line)}
        return {"gate": True, "size": len(line), "words": words}

    def deliver(self, line):
        self.out.mkdir(parents=True, exist_ok=True)
        target = self.out / SOURCE
        target.write_bytes(line.encode("utf-8"))
        return target

    def run(self):
        try:
            line = self.fetch()
        except OSError as err:
            print(json.dumps({"gate": False, "reason": "unreadable", "detail": str(err)}))
            return 1
        report = self.inspect(line)
        if not report["gate"]:
            print(json.dumps(report))
            return 1
        where = self.deliver(line)
        print(json.dumps({
            "gate": True,
            "tag": self.tag,
            "size": report["size"],
            "words": report["words"],
            "wrote": where.name,
        }))
        return 0


if __name__ == "__main__":
    raise SystemExit(Courier(pathlib.Path(__file__).resolve().parent).run())
