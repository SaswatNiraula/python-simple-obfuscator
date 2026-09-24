import ast
import builtins

class ProxyChanger(ast.NodeTransformer):
    def __init__(self):
        self.functions = set()
        self.proxyName = "PROXY"

    def change(self, tree):
        self.collectFunctions(tree)
        if len(self.functions) == 0:
            return tree
        self.pickProxyName(tree)
        return self.visit(tree)

    def collectFunctions(self, tree):

        for statement in tree.body:
            if isinstance(statement, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                self.functions.add(statement.name)

    def pickProxyName(self, tree):

        used = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                used.add(node.id)
        for candidate in ("PROXY", "PROX", "CALLER"):
            if candidate not in used and candidate not in dir(builtins):
                self.proxyName = candidate
                return

    def insertProxy(self, name):

        key = ast.Subscript(
            value=ast.Name(self.proxyName),
            slice=ast.Constant(name),
        )
        return ast.Assign(targets=[key], value=ast.Name(name))

    def visit_Module(self, node):
        body = []

        empty = ast.Assign(
            targets=[ast.Name(self.proxyName)],
            value=ast.Call(func=ast.Name("dict"), args=[], keywords=[]),
        )
        body.append(empty)

        for statement in node.body:
            body.append(statement)
            name = getattr(statement, "name", None)
            if name in self.functions:
                body.append(self.insertProxy(name))

        node.body = body
        return self.generic_visit(node)

    def visit_Call(self, node):

        func = node.func
        if isinstance(func, ast.Name) and func.id in self.functions:
            key = ast.Subscript(
                value=ast.Name(self.proxyName),
                slice=ast.Constant(func.id),
            )
            return ast.Call(func=key, args=node.args, keywords=node.keywords)

        return node
