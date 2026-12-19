import unittest
from Parser import parse, ParseError
from Codegen import generate_tac, as_quadruples, as_triples, as_indirect_triples
from Postfix import to_postfix


def compile_source(source, **kwargs):
    return generate_tac(parse(source)[0], **kwargs).records


class CompilerTests(unittest.TestCase):
    def test_fold_and_precedence(self):
        ast, _ = parse("x = -(2 + 3 * 4) + a")
        before = to_postfix(ast)[0]
        records = generate_tac(ast, fold_constants=True).records
        self.assertEqual(as_quadruples(records), [("+", "-14", "a", "t1"), ("=", "t1", "-", "x")])
        self.assertEqual(to_postfix(ast)[0], before)

    def test_preserve_division_and_decimal(self):
        for text in ["x = 4 / 0", "x = 4 / 2", "x = 1.5 + 2"]:
            self.assertEqual(len(compile_source(text, fold_constants=True)), 2)

    def test_avoid_temporary_collisions(self):
        code = compile_source("x = a+b; t1 = x+1; y=t1+t2")
        self.assertEqual(code[0].result, "t3")

    def test_assignment_invalidates_reuse(self):
        code = compile_source("x = a+b; a = 2; y = a+b")
        self.assertEqual([r.op for r in code].count("+"), 2)

    def test_commutative_reuse_and_references(self):
        code = compile_source("x = (a+b)*(b+a)")
        self.assertEqual(len(code), 3)
        self.assertEqual(len(compile_source("x=(a-b)*(b-a)")), 4)
        self.assertEqual(len(compile_source("x=(a+b)*(b+a)", cse=False)), 4)
        self.assertEqual(as_triples(code)[-1], (2, "=", "(1)", "x"))
        self.assertEqual(as_indirect_triples(code)[1], [(0, 0), (1, 1), (2, 2)])

    def test_invalid(self):
        with self.assertRaises(ParseError):
            parse("x=(a+)")


    def test_statement_separators_and_crlf(self):
        for text in ["x = 1 y = 2", "1 2", "a(b)"]:
            with self.assertRaisesRegex(ParseError, "between statements"):
                parse(text)
        ast, _ = parse("x=1\r\ny=2\rz=3")
        self.assertEqual(len(ast), 3)
        self.assertEqual(len(parse("x=(1+\n2); y=4")[0]), 2)

    def test_compile_report(self):
        from compile_ir import compile_report
        result = compile_report("x=(2+3)*4", fold_constants=True)
        self.assertEqual(result["quadruples"], [("=", "20", "-", "x")])
        self.assertEqual(result["instruction_count"], 1)
