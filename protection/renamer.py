import ast
import builtins
import keyword
import random
import string

LETTERS = string.ascii_lowercase

class Renamer(ast.NodeTransformer):
    def __init__(self):
        self.taken = set()
        self.defined = set()
        self.safe = set()
        self.renamed = {}

    def change(self, tree):

        self.collectNames(tree)
        self.buildMap()
        return self.visit(tree)

    def collectNames(self, tree):
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.defined.add(node.name)
            elif isinstance(node, ast.arg):
                self.defined.add(node.arg)
            elif isinstance(node, ast.ExceptHandler) and node.name:
                self.defined.add(node.name)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    self.collectTarget(target)
            elif isinstance(node, ast.AnnAssign):
                self.collectTarget(node.target)
            elif isinstance(node, (ast.For, ast.AsyncFor)):
                self.collectTarget(node.target)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    self.safe.add(alias.asname or alias.name)
            elif isinstance(node, ast.Name):
                self.taken.add(node.id)

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self.safe.add(item.name)

    def collectTarget(self, target):
        if isinstance(target, ast.Name):
            self.defined.add(target.id)
        elif isinstance(target, (ast.Tuple, ast.List)):
            for entry in target.elts:
                self.collectTarget(entry)

    def buildMap(self):
        for name in self.defined:
            if name in self.safe:
                continue
            if "__" in name:
                continue
            newName = self.makeName()
            self.renamed[name] = newName
            self.taken.add(newName)

    def makeName(self):

        while True:
            length = random.randint(1, 4)
            candidate = "".join(random.choice(LETTERS) for _ in range(length))
            if candidate in self.taken:
                continue
            if candidate in keyword.kwlist:
                continue
            if candidate in dir(builtins):
                continue
            return candidate

    def visit_Name(self, node):
        if node.id in self.renamed:
            node.id = self.renamed[node.id]
        return node

    def visit_arg(self, node):
        if node.arg in self.renamed:
            node.arg = self.renamed[node.arg]
        return node

    def visit_FunctionDef(self, node):
        if node.name in self.renamed:
            node.name = self.renamed[node.name]
        return self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):
        if node.name in self.renamed:
            node.name = self.renamed[node.name]
        return self.generic_visit(node)

    def visit_ClassDef(self, node):
        if node.name in self.renamed:
            node.name = self.renamed[node.name]
        return self.generic_visit(node)

    def visit_keyword(self, node):

        if node.arg and node.arg in self.renamed:
            node.arg = self.renamed[node.arg]
        return node

    def visit_ExceptHandler(self, node):
        if node.name in self.renamed:
            node.name = self.renamed[node.name]
        return self.generic_visit(node)

    def visit_Global(self, node):
        node.names = [self.renamed.get(name, name) for name in node.names]
        return node

    def visit_Nonlocal(self, node):
        node.names = [self.renamed.get(name, name) for name in node.names]
        return node
