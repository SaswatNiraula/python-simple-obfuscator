import ast

from protection.stringencryptor import hideString

class CodeChanger(ast.NodeTransformer):
    def visit_JoinedStr(self, node):

        return node

    def visit_Constant(self, node):

        if isinstance(node.value, str) and len(node.value) > 0:
            newCode = hideString(node.value)

            expression = ast.parse(newCode, mode="eval")
            return expression.body

        return node
