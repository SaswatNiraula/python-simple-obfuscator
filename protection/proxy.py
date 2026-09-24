import ast
import builtins
import keyword
import random

from protection.renamer import STARTS, REST

class ProxyChanger(ast.NodeTransformer):
    def __init__(self):
        self.proxyNames = {}

    def change(self, tree):
        self.collectFunctions(tree)
        if len(self.functions) == 0:
            return tree
        self.makeProxyNames(tree)
        return self.visit(tree)

    def collectFunctions(self, tree):

        self.functions = set()
        for statement in tree.body:
            if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.functions.add(statement.name)

    def makeProxyNames(self, tree):

        used = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                used.add(node.id)

        for name in self.functions:
            used.add(name)
            while True:
                parts = [random.choice(STARTS)] + random.choices(REST, k=7)
                if "8" not in parts:
                    spot = random.randint(1, 7)
                    parts[spot] = "8"
                candidate = "".join(parts)
                if candidate in used:
                    continue
                if candidate in keyword.kwlist:
                    continue
                if candidate in dir(builtins):
                    continue
                self.proxyNames[name] = candidate
                used.add(candidate)
                break

    def emptyDict(self, name):

        return ast.Assign(
            targets=[ast.Name(self.proxyNames[name])],
            value=ast.Call(func=ast.Name("dict"), args=[], keywords=[]),
        )

    def insertProxy(self, name):

        key = ast.Subscript(
            value=ast.Name(self.proxyNames[name]),
            slice=ast.Constant(name),
        )
        return ast.Assign(targets=[key], value=ast.Name(name))

    def visit_Module(self, node):
        body = []

        for name in self.functions:
            body.append(self.emptyDict(name))

        for statement in node.body:
            body.append(statement)
            if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                body.append(self.insertProxy(statement.name))

        node.body = body
        return self.generic_visit(node)

    def visit_Call(self, node):

        node = self.generic_visit(node)

        func = node.func
        if isinstance(func, ast.Name) and func.id in self.functions:
            key = ast.Subscript(
                value=ast.Name(self.proxyNames[func.id]),
                slice=ast.Constant(func.id),
            )
            return ast.Call(func=key, args=node.args, keywords=node.keywords)

        return node
