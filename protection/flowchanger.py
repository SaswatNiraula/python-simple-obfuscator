import ast
import random

class FlowChanger(ast.NodeTransformer):
    def makePredicate(self):
      
        a = random.randint(2, 1000000)
        b = random.randint(2, 1000000)
        value = a * b

        predicate = ast.Compare(
            left=ast.BinOp(ast.Constant(a), ast.Mult(), ast.Constant(b)),
            ops=[ast.Eq()],
            comparators=[ast.Constant(value)],
        )
        return predicate

    def wrapAssignments(self, body):
       
        wrapped = []
        for statement in body:
            if isinstance(statement, ast.Assign):
                test = self.makePredicate()
                wrapper = ast.If(test=test, body=[statement], orelse=[])
                wrapped.append(wrapper)
            else:
                wrapped.append(statement)
        return wrapped

    def visit_Module(self, node):
        node.body = self.wrapAssignments(node.body)
       
        return self.generic_visit(node)

    def visit_FunctionDef(self, node):
        node.body = self.wrapAssignments(node.body)
        return self.generic_visit(node)
