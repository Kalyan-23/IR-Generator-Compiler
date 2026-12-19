"""Conservative, bottom-up integer folding. Keep the input syntax tree intact."""
import operator
from Parser import AssignNode, BinOpNode, IdentNode, NumberNode, UnaryOpNode

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul}


def names(node):
    if isinstance(node, IdentNode):
        yield node.name
    elif isinstance(node, AssignNode):
        yield node.target
        yield from names(node.expr)
    elif isinstance(node, BinOpNode):
        yield from names(node.left)
        yield from names(node.right)
    elif isinstance(node, UnaryOpNode):
        yield from names(node.operand)


def integer(node):
    if not isinstance(node, NumberNode):
        return False
    digits = node.value.lstrip("-")
    return len(digits) <= 128 and digits.isdecimal()


def fold(node):
    if isinstance(node, AssignNode):
        return AssignNode(node.target, fold(node.expr))
    if isinstance(node, UnaryOpNode):
        arg = fold(node.operand)
        if node.op == "-" and integer(arg):
            return NumberNode(str(-int(arg.value)))
        return UnaryOpNode(node.op, arg)
    if isinstance(node, BinOpNode):
        left, right = fold(node.left), fold(node.right)
        if node.op in OPS and integer(left) and integer(right):
            value = OPS[node.op](int(left.value), int(right.value))
            return NumberNode(str(value))
        return BinOpNode(node.op, left, right)
    return node
