#!/usr/bin/env python3
"""file_system_sim - In-memory filesystem simulation."""
import argparse, json, time

class INode:
    def __init__(self, name, is_dir=False):
        self.name = name; self.is_dir = is_dir
        self.children = {} if is_dir else None
        self.data = "" if not is_dir else None
        self.size = 0; self.created = time.time(); self.modified = time.time()

class FileSystem:
    def __init__(self):
        self.root = INode("/", True); self.cwd = self.root; self.path = ["/"]

    def _resolve(self, path):
        if path == "/": return self.root
        parts = path.strip("/").split("/")
        node = self.root if path.startswith("/") else self.cwd
        for p in parts:
            if p == "..": continue  # simplified
            if not node.is_dir or p not in node.children: return None
            node = node.children[p]
        return node

    def mkdir(self, name):
        if name in self.cwd.children: return f"exists: {name}"
        self.cwd.children[name] = INode(name, True); return f"mkdir: {name}"

    def touch(self, name, content=""):
        f = INode(name); f.data = content; f.size = len(content)
        self.cwd.children[name] = f; return f"touch: {name}"

    def ls(self):
        items = []
        for name, node in sorted(self.cwd.children.items()):
            t = "d" if node.is_dir else "-"
            items.append(f"{t} {node.size:>6d} {name}")
        return "\n".join(items) if items else "(empty)"

    def cat(self, name):
        node = self.cwd.children.get(name)
        if not node or node.is_dir: return f"not found: {name}"
        return node.data

    def cd(self, name):
        if name == "/": self.cwd = self.root; self.path = ["/"]; return "/"
        node = self.cwd.children.get(name)
        if not node or not node.is_dir: return f"not a directory: {name}"
        self.cwd = node; self.path.append(name); return "/".join(self.path)

    def stat(self):
        def count(node):
            if not node.is_dir: return 1, node.size
            files = total = 0
            for c in node.children.values():
                f, s = count(c); files += f; total += s
            return files, total
        files, size = count(self.root)
        return {"files": files, "total_size": size, "cwd": "/".join(self.path)}

def main():
    p = argparse.ArgumentParser(description="Filesystem simulation")
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    fs = FileSystem()
    if args.demo:
        print(fs.mkdir("home")); print(fs.mkdir("etc"))
        print(fs.cd("home")); print(fs.touch("hello.txt", "Hello World!"))
        print(fs.touch("data.csv", "a,b,c\n1,2,3\n"))
        print(fs.ls()); print(f"\ncat hello.txt: {fs.cat('hello.txt')}")
        print(f"\n{json.dumps(fs.stat(), indent=2)}")
    else:
        print("Filesystem shell. Commands: ls, cd, mkdir, touch, cat, stat, exit")
        while True:
            try:
                cmd = input(f"{'/'.join(fs.path)}$ ").strip().split(None, 1)
                if not cmd: continue
                if cmd[0] == "exit": break
                elif cmd[0] == "ls": print(fs.ls())
                elif cmd[0] == "cd": print(fs.cd(cmd[1] if len(cmd) > 1 else "/"))
                elif cmd[0] == "mkdir": print(fs.mkdir(cmd[1]))
                elif cmd[0] == "touch": print(fs.touch(cmd[1] if len(cmd) > 1 else "new"))
                elif cmd[0] == "cat": print(fs.cat(cmd[1]))
                elif cmd[0] == "stat": print(json.dumps(fs.stat(), indent=2))
            except (EOFError, KeyboardInterrupt): break

if __name__ == "__main__":
    main()
