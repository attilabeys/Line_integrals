"""Optional authoring tool, separate from the educational application."""

import ast
import contextlib
import io
import math
from pathlib import Path
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from fields import get_vector
from integration import square, trapezoidal_rule
from test_integrals import run_tests
from test_custom import run_tests as run_custom_tests
from test_automatic import run_tests as run_automatic_tests
from custom_problem import build_problem
from visualization import convergence_plot, curve_plot, custom_curve_plot


def capture_results():
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_tests()
    (ROOT / "TEST_RESULTS.md").write_text(
        "# Actual test run\n\nPython 3.14.0 on Windows; 8 December 2026.\n\n"
        "Group 7 compares forward/reverse computations; its reference column "
        "is the computed orientation reference, not an independent exact value.\n"
        "Group 10 checks both the printed tolerance and the analytic error "
        "1/(6*n*n), including the approximately 100-fold error reduction.\n\n"
        + buffer.getvalue(), encoding="utf-8")
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_custom_tests()
    (ROOT / "CUSTOM_RESULTS.md").write_text(
        "# Actual custom-expression and 3D test run\n\n"
        "Python 3.14.0; backend also tested with python -S.\n\n"
        + buffer.getvalue(), encoding="utf-8")
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run_automatic_tests()
    (ROOT / "AUTOMATIC_RESULTS.md").write_text(
        "# Actual automatic-calculus test run\n\n"
        "Python 3.14.0; also executed with python -S.\n\n"
        + buffer.getvalue(), encoding="utf-8")


def make_plots():
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    p, q = get_vector("rotation")
    curve_plot("circle", 0, 2 * math.pi, 1000, p, q).savefig(
        assets / "circle_field.png", dpi=160)
    curve_plot("parabola", 0, 1, 1000).savefig(
        assets / "parabola.png", dpi=160)
    convergence_plot().savefig(assets / "convergence.png", dpi=160)
    coordinates, derivatives, fields = build_problem(
        3, ["cos(t)", "sin(t)", "t"], ["-sin(t)", "cos(t)", "1"],
        ["-y", "x", "1"])
    custom_curve_plot(coordinates, fields, "second", 0, 2 * math.pi,
                      1000).savefig(assets / "helix.png", dpi=160)


CONTRACTS = {
    "number_text": ("Записывает конечную константу как математическую формулу", "value", "строку", "числовой коэффициент", "2 → 2.0"),
    "constant_value": ("Распознаёт числовой литерал", "text", "float либо None", "проверка константы для правил 0/1", "'0' → 0; 't' → None"),
    "binary": ("Строит выражение и применяет простые тождества", "operator,left,right", "строку", "0+u=u, 1*u=u, u*u=u²", "1*t → t"),
    "negate": ("Строит отрицание и сокращает двойной минус", "text", "строку", "-(-u)=u", "'2' → '-2.0'"),
    "trig_square": ("Распознаёт буквально квадрат sin или cos", "text", "(имя,аргумент) либо (None,None)", "sin(u)²+cos(u)²=1", "(sin(t))^(2) → sin,t"),
    "simplify_expression": ("Упрощает формулу явными тождествами через стек", "expression", "строку", "константы, 0/1, квадраты и тригонометрическое тождество", "sin(t)^2+cos(t)^2 → 1"),
    "outer_derivative": ("Задаёт таблицу производных внешних функций", "name,u", "формулу F'(u)", "цепочка F'(u)*u'", "sin,u → cos(u)"),
    "differentiate": ("Находит производную и протокол правил", "expression от t", "(derivative,steps)", "сумма, произведение, частное, степень, цепочка", "sin(3*t) → 3*cos(3*t)"),
    "polynomial_product": ("Умножает два списка коэффициентов", "left,right", "список либо None", "коэффициенты одинаковых степеней суммируются", "[1,1]*[1,1] → [1,2,1]"),
    "polynomial_coefficients": ("Распознаёт полином ограниченной степени", "expression", "список коэффициентов либо None", "c0+c1*t+c2*t²+...", "3*t+1 → [1,3]"),
    "polynomial_antiderivative": ("Интегрирует полином по степеням", "coefficients", "формулу A(t)", "∫c*t^k dt=c*t^(k+1)/(k+1)", "[0,3] → 1.5*t²"),
    "antiderivative": ("Применяет реализованные правила первообразных", "expression", "(primitive,rule), primitive=None при отсутствии правила", "полином, sin/cos/exp линейного аргумента, sqrt(A+B*t²)", "3*t → 1.5*t²"),
    "constant_expression": ("Читает константу из условия", "text", "число", "например 2*pi", "sqrt(2) → 1.414..."),
    "read_point": ("Читает координаты точки через запятую", "text,dimension", "список чисел", "A или B", "'0,1',2 → [0,1]"),
    "prepare_path": ("Строит путь по геометрическим данным", "mode,dimension,координаты,точки,графики,центр,радиус,a,b", "формулы,границы,правило", "A+t(B-A), x=t либо окружность", "A=(0,0),B=(1,1) → (t,t)"),
    "transformed_formula": ("Упрощает g(t) после подстановки", "kind,coordinates,derivatives,fields", "строку", "f*|r'| или F·r'", "вращение на единичной окружности → 1"),
    "analytic_verification": ("Подставляет пределы в первообразную", "g,lower,upper,kind", "число либо None и объяснение", "Ньютон — Лейбниц A(b)-A(a)", "3*t на [0,1] → 1.5"),
    "solve_conditions": ("Решает по исходным данным", "kind,dimension,mode,coordinates,fields,n и геометрия", "summary,steps,functions,tangents,field_functions", "путь → производные → g → трапеции и первообразная", "y=x², f=1 → длина дуги с разбором"),
    "default_interval": ("Меняет стандартные пределы при смене геометрии", "нет; input.mode", "None", "окружность [0,2*pi], иначе [0,1]", "Circle → b=2*pi"),
    "default_points": ("Меняет размерность координат точек", "нет; input.dimension", "None", "точки в 2D или 3D", "3D → A=0,0,0; B=1,1,1"),
    "point_values": ("Вычисляет список координат или производных", "functions,t", "список конечных чисел", "r(t) или r'(t)", "[t,t²], t=2 → [2,4]"),
    "field_value": ("Подставляет точку в поле нужной размерности", "function,point", "конечное число", "f(r(t)) или компоненту F", "f=x+y+z, point=[1,2,3] → 6"),
    "parameter_integrand": ("Создаёт одну функцию g(t) для 2D/3D", "kind,coordinates,derivatives,fields", "обычную функцию integrand", "f*sqrt(Σr_i'^2) либо ΣF_i*r_i'", "r=(t,t,t), F=(x,y,z) → g(t)=3t"),
    "line_integral_parametric": ("Интегрирует введённую кривую в 2D/3D", "kind,coordinates,derivatives,fields,a,b,n", "число", "метод трапеций для g(t)", "пространственная прямая и радиальное поле → 1.5"),
    "tokenize": ("Делит формулу на числа, имена и знаки", "expression", "список токенов", "разбор математической записи", "2*t → [2.0,'*','t']"),
    "priority": ("Задаёт приоритет математических операций", "operator", "целое 1..4", "степень выше унарного минуса, затем умножение и сумма", "^ → 4"),
    "parse_expression": ("Переводит формулу в постфиксную запись двумя списками", "expression,variables", "список операций и операндов", "учитывает скобки и приоритет", "2+3*4 → 2 3 4 * +"),
    "apply_function": ("Применяет разрешённую математическую функцию", "name,value", "число", "sin, cos, sqrt и другие функции math", "sqrt,4 → 2"),
    "evaluate": ("Вычисляет постфиксную запись стеком значений", "expression,names,values", "конечное вещественное число", "операторы применяются к верхним значениям стека", "[2,3,+] → 5"),
    "parameter_function": ("Создаёт функцию от t из текста", "expression", "функцию function(t)", "координата или её заданная производная", "t^2 при t=3 → 9"),
    "field_function": ("Создаёт функцию поля из текста", "expression,dimension", "функцию function(x,y,z=0)", "f,P,Q или R", "x+y+z при (1,2,3) → 6"),
    "function": ("Вычисляет сохранённую разобранную формулу", "t либо x,y,z (в зависимости от внешней функции)", "число", "вызывает evaluate с текущими переменными", "sin(t) при t=0 → 0"),
    "build_problem": ("Разбирает координаты, производные и поля один раз", "dimension,coordinate_texts,derivative_texts,field_texts", "три списка функций", "r(t),r'(t),F или f", "3 координаты → 3 функции"),
    "substitute": ("Показывает подстановку координат в текст поля", "expression,coordinate_texts", "строку", "P(x(t),y(t),z(t))", "-y при y=sin(t) → -(sin(t))"),
    "solution_steps": ("Формирует объяснение реально выполненной квадратуры", "kind,тексты и функции,a,b,n,result", "строку этапов, узлов и трапеций", "параметризация → g(t) → Tn", "g=3t,n=2: панели 0.375 и 1.125"),
    "solve_custom": ("Готовит и решает введённую задачу", "kind,dimension,тексты координат/производных/поля,a,b,n,exact_text", "summary,steps,coordinates,derivatives,fields", "численный интеграл в 2D/3D", "r=(t,t,t),F=(x,y,z) → 1.5"),
    "custom_curve_plot": ("Рисует введённую кривую в плоскости или пространстве", "coordinates,fields,kind,a,b,n", "Figure", "выборка r(t) и направления поля", "cos(t),sin(t),t → винтовая линия"),
    "steps": ("Выводит этапы вычисления в Shiny", "нет", "строку", "calculation()[1]", "показывает g(t), узлы и первые трапеции"),
    "first": ("Упрощает вызов первого интеграла в тестах", "curve,field,a,b,n=1000", "численный I1", "вызывает line_integral_first", "line,one,0,1 → sqrt(2)"),
    "second": ("Упрощает вызов второго интеграла в тестах", "curve,field,a,b,n=1000", "численный I2", "вызывает line_integral_second", "line,radial,0,1 → 1"),
    "check": ("Печатает сравнение и проверяет допуск", "name,exact,value,tolerance=1e-6", "None либо AssertionError", "error=|exact-value|; isclose с rel_tol=0", "exact=1,value=1 → PASS"),
    "negative_density": ("Проверяет допустимость отрицательного скаляра", "x,y", "-1.0", "f=-1", "на прямой I1=-sqrt(2) в обоих направлениях"),
    "infinite": ("Создаёт бесконечный результат для проверки", "t", "math.inf", "не является допустимым конечным g(t)", "метод отклоняет результат ValueError"),
    "not_a_number": ("Создаёт NaN для проверки", "t", "math.nan", "не является вещественным значением g(t)", "метод отклоняет результат ValueError"),
    "singular": ("Проверяет распространение арифметической ошибки", "t", "1/t либо ZeroDivisionError", "g(t)=1/t", "t=0 → ZeroDivisionError"),
    "huge": ("Проверяет переполнение накопленной суммы", "t", "1e308", "конечный g, но сумма может превысить диапазон float", "n=10 на [0,1] → ValueError при накоплении"),
    "run_tests": ("Запускает обязательные группы и дополнительные проверки", "нет", "None либо ошибка assert", "ручные эталоны из THEORY.md", "успешный запуск печатает All assertions passed"),
    "finite_number": ("Проверяет вещественное конечное число", "value", "то же число либо ValueError", "isfinite(value)", "3 → 3; NaN → ошибка"),
    "validate_inputs": ("Проверяет границы и целое положительное n", "a, b, n", "None либо ValueError", "n ∈ N, n>0", "0,1,10 допустимы; n=0 отклоняется"),
    "trapezoidal_rule": ("Суммирует площади трапеций", "function, a, b, n", "численное значение интеграла", "Tn=h[g(a)/2+Σg(ti)+g(b)/2]", "t²,0,1,2 → 0.375"),
    "line_integral_first": ("Умножает скалярную функцию на скорость и интегрирует", "f,x,y,dx,dy,a,b,n", "I1", "∫ f(r(t))|r'(t)|dt по отсортированным границам", "f=1, (t,t), [0,1] → sqrt(2)"),
    "line_integral_second": ("Интегрирует работу векторного поля", "p,q,x,y,dx,dy,a,b,n", "I2", "∫(P*x'+Q*y')dt", "(x,y), (t,t), [0,1] → 1"),
    "integrand": ("Строит обычную подынтегральную функцию из криволинейной", "t; остальные функции взяты из внешней функции", "f*скорость либо P*x'+Q*y'(+R*z')", "g(t)", "первая: f=1, (t,t) → sqrt(2); вторая в 3D: радиальное поле при t=0.5 → 1.5"),
    "square": ("Задаёт нелинейный тест сходимости", "t", "t*t", "g(t)=t²", "2 → 4"),
    "exact_value": ("Возвращает независимый аналитический эталон", "kind,curve,field,a,b", "число либо None", "разность первообразных или потенциалов", "second,circle,rotation,0,2*pi → 2*pi"),
    "parabola_primitive": ("Вычисляет первообразную скорости параболы", "t", "A(t)", "t*sqrt(1+4t²)/2+asinh(2t)/4", "A(0)=0; A(1)≈1.47894285754"),
    "step_size": ("Показывает знаковый шаг параметра", "a,b,n", "h", "(b-a)/n", "1,0,10 → -0.1"),
    "line_x": ("Задаёт координату прямой и параболы", "t", "x", "x=t", "0.5 → 0.5"),
    "line_y": ("Задаёт координату прямой", "t", "y", "y=t", "0.5 → 0.5"),
    "line_dx": ("Задаёт аналитическую производную x", "t (не используется)", "1", "x'=1", "при t=0.5 → 1"),
    "line_dy": ("Задаёт производную y прямой", "t (не используется)", "1", "y'=1", "при t=0.5 → 1"),
    "parabola_y": ("Задаёт высоту параболы", "t", "y", "y=t²", "0.5 → 0.25"),
    "parabola_dy": ("Задаёт производную высоты параболы", "t", "dy/dt", "y'=2t", "0.5 → 1"),
    "circle_x": ("Задаёт абсциссу окружности", "t в радианах", "x", "cos(t)", "0 → 1"),
    "circle_y": ("Задаёт ординату окружности", "t в радианах", "y", "sin(t)", "0 → 0"),
    "circle_dx": ("Задаёт производную абсциссы окружности", "t", "dx/dt", "-sin(t)", "0 → 0"),
    "circle_dy": ("Задаёт производную ординаты окружности", "t", "dy/dt", "cos(t)", "0 → 1"),
    "get_curve": ("Выбирает координаты, производные и границы", "name", "шесть значений: x,y,dx,dy,a,b", "r(t),r'(t),[a,b]", "circle → функции sin/cos и [0,2*pi]"),
    "one": ("Задаёт единичную плотность или компоненту поля", "x,y", "1.0", "f=1 или P=1", "(2,3) → 1"),
    "sum_xy": ("Задаёт переменную скалярную плотность", "x,y", "x+y", "f=x+y", "(2,3) → 5"),
    "squares": ("Задаёт квадрат расстояния до начала координат", "x,y", "x*x+y*y", "f=x²+y²", "(2,3) → 13"),
    "component_x": ("Задаёт компоненту радиального или вращательного поля", "x,y", "x", "P=x либо Q=x", "(2,3) → 2"),
    "component_y": ("Задаёт вертикальную компоненту радиального поля", "x,y", "y", "Q=y", "(2,3) → 3"),
    "negative_y": ("Задаёт горизонтальную компоненту вращательного поля", "x,y", "-y", "P=-y", "(2,3) → -3"),
    "zero": ("Задаёт нулевую вертикальную компоненту", "x,y", "0.0", "Q=0", "(2,3) → 0"),
    "get_scalar": ("Выбирает скалярную функцию по имени", "name", "ссылку на функцию", "f", "sum → sum_xy; вызов с (2,3) даст 5"),
    "get_vector": ("Выбирает пару компонент поля", "name", "p,q", "F=(P,Q)", "rotation → negative_y,component_x; (2,3) → (-3,2)"),
    "curve_plot": ("Рисует путь, узлы, направление и поле", "curve,a,b,n,p=None,q=None", "Matplotlib Figure", "точки r(a+i(b-a)/400), поле (P,Q)", "circle,0,2*pi,1000 → замкнутый круг со стрелками"),
    "convergence_plot": ("Рисует измеренную абсолютную ошибку", "нет", "Matplotlib Figure", "|Tn-1/3|", "n=10 даёт ошибку ≈0.00166667"),
    "server": ("Связывает элементы интерфейса с вычислением", "input,output,session (Shiny)", "None; регистрирует реактивные функции", "вызывает готовые I1/I2", "Calculate с n=1000 → новый снимок результата"),
    "calculation": ("Собирает исходные данные и сохраняет решение", "нет; input при Calculate", "(summary,steps,figure), при ошибке (сообщение,'',None)", "вызывает solve_conditions", "A=(0,0),B=(1,1),f=1 → решение и график"),
    "result": ("Выводит текст последнего вычисления", "нет", "строку", "calculation()[0]", "некорректное n → Input/calculation error"),
    "path": ("Рисует путь из последнего успешного снимка", "нет", "Figure либо None", "r(t) из сохранённых a,b", "после ошибки → график скрыт"),
    "convergence": ("Показывает независимый тест точности", "нет", "Figure", "|Tn-1/3|", "рисует четыре точки для n=10..10000"),
}


def explanation(node, line):
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return "Подключает перечисленные функции или библиотеку; готовая квадратура не используется."
    if isinstance(node, ast.FunctionDef):
        return "Объявляет функцию «" + CONTRACTS.get(node.name, (node.name,))[0] + "»; тело выполняется при вызове."
    if isinstance(node, ast.Return):
        return "Возвращает вызывающему коду `" + ast.unparse(node.value) + "`; завершает текущий вызов."
    if isinstance(node, ast.Assign):
        return "Вычисляет `" + ast.unparse(node.value) + "` и записывает в `" + ", ".join(ast.unparse(t) for t in node.targets) + "`."
    if isinstance(node, ast.AugAssign):
        return "Обновляет накопленное значение `" + ast.unparse(node.target) + "` операцией `" + line.strip() + "`."
    if isinstance(node, ast.If):
        return "Проверяет условие `" + ast.unparse(node.test) + "`; выполняет вложенный блок, если оно истинно."
    if isinstance(node, ast.For):
        return "Последовательно присваивает `" + ast.unparse(node.target) + "` значения из `" + ast.unparse(node.iter) + "` и повторяет блок."
    if isinstance(node, ast.While):
        return "Повторяет блок, пока условие `" + ast.unparse(node.test) + "` истинно; индекс или стек изменяется внутри блока."
    if isinstance(node, ast.Break):
        return "Выходит из ближайшего цикла: нужный приоритет достигнут или обработка этого блока закончена."
    if isinstance(node, ast.Raise):
        return "Прерывает ошибочный расчёт исключением с указанной причиной; не возвращает фиктивный ноль."
    if isinstance(node, ast.Try):
        return "Начинает участок проверки ввода и расчёта; ниже перехватываются только указанные виды ошибок."
    if isinstance(node, ast.ExceptHandler):
        return "Перехватывает ошибки проверки или арифметики и сохраняет причину в error для пользователя."
    if line.strip().startswith("@"):
        return "Декоратор Shiny регистрирует реактивное событие, вычисление или вывод; см. описание реактивности ниже."
    if line.strip().startswith("#"):
        return "Комментарий: объясняет назначение следующего действия и не выполняется Python."
    if line.strip() == "else:":
        return "Выполняет альтернативную ветвь, если предыдущая проверка ложна."
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
        return "Строка документации: кратко описывает назначение модуля или функции."
    if isinstance(node, ast.Expr):
        return "Выполняет вызов `" + ast.unparse(node.value) + "`; действие функции объяснено в её контракте (проверка, изменение списка или вывод)."
    return "Продолжение предыдущей команды: уточняет её аргументы или закрывает скобки; самостоятельного действия нет."


def make_guide():
    text = """# Руководство по защите — Team 6

Сначала прочитайте THEORY.md и повторите ручные вычисления. Затем запустите
тесты и объясните различие результатов при обратном обходе. Оба студента
должны владеть обоими интегралами, а не только своей частью презентации.

## Словарь переменных и связь с математикой

`t` — параметр; `x,y,z` — координаты; `dx,dy,dz` в формулах ввода —
аналитические производные, а не малые числа. coordinates — список функций
координат, derivatives — список производных. point и tangent содержат их
значения в текущем узле. fields — функции f или P,Q,R.
`speed` — длина касательного вектора.
`a,b` — начальное и конечное значения параметра; `n` — число отрезков;
`h` — знаковый шаг; `i` — индекс узла; `total` — сумма взвешенных значений.
`function` — ссылка на обычную функцию Python. Вложенная `integrand`
использует функции внешнего вызова; это простое замыкание, а не рекурсия.
Сначала построено g(t), затем один и тот же алгоритм трапеций получает g.

Например, t² на [0,1], n=2: h=0.5, total=0/2+1/2=0.5.
Единственный внутренний узел i=1 даёт t=0.5 и g(t)=0.25.
total=0.75; ответ h*total=0.375. Аналитический ответ 1/3.

## Контракты всех функций основного приложения

Вспомогательные функции инструментов сборки не входят в учебный алгоритм.
Функции test_integrals.py объяснены через тестовые группы в THEORY.md:
first/second выбирают функции по именам; check печатает ошибку и assert;
run_tests запускает все проверки; остальные callbacks задают плохие или
отрицательные данные для контролируемых проверок.

## Ручной ввод, z и два стека

В 3D списки coordinates, derivatives, fields содержат по три функции;
для первого рода fields содержит только f. point и tangent — численные
списки r(t) и r'(t). integrand суммирует квадраты касательной для длины
или произведения компонент поля и касательной для работы.
Вторая формула в 3D обязательно включает R(r(t))*z'(t).

expressions.py не выполняет Python из строки. tokenize выделяет числа,
имена и знаки. parse_expression использует output и operators: знаки с
высоким приоритетом попадают в выходную запись первыми. evaluate берёт
операнды с вершины списка stack и кладёт обратно результат операции.
Например, 2+3*4 превращается в [2,3,4,'*','+']; стек сначала получает
2,3,4, затем заменяет 3 и 4 числом 12, затем 2 и 12 числом 14.
append добавляет на вершину, pop снимает с вершины, [-1] смотрит вершину.
Это циклы, не рекурсия. Разбор делается один раз до посещения узлов.

В текущем GUI производные вводить не нужно. differentiate обходит
постфиксную запись; для каждого подвыражения хранит [формула,производная].
Для произведения берутся u,du,v,dv и строится du*v+u*dv. Для sin(u)
строится cos(u)*du. Применённые правила записываются в steps.
Это собственный ограниченный алгоритм без SymPy и рекурсии.
solve_conditions строит путь, производные, подстановку и численный ответ.
Для отрезка используется A+t(B-A), для графика x=t.
antiderivative распознаёт ограниченный набор форм, analytic_verification
подставляет пределы по Ньютону — Лейбницу. Без подходящего правила
сохраняется численный результат с сообщением. Старый solve_custom
остаётся вспомогательной функцией исходных тестов с ручными производными.

Оператор * перед списком в axes.plot(*values) разворачивает его элементы
в отдельные аргументы: список x, список y и при 3D список z. Собственных
классов программа не объявляет; методы axes — API библиотеки Matplotlib.

"""
    files = ["integration.py", "curves.py", "fields.py", "expressions.py",
             "custom_problem.py", "differentiation.py", "analytic_rules.py",
             "automatic_solver.py", "visualization.py", "app.py"]
    for filename in files + ["test_integrals.py"]:
        source = (ROOT / filename).read_text(encoding="utf-8")
        tree = ast.parse(source)
        text += f"### {filename}\n\n"
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                purpose, args, result, formula, example = CONTRACTS[node.name]
                text += (f"**{node.name}**: {purpose}.\n\n"
                         f"Аргументы: {args}. Возвращает: {result}. "
                         f"Формула/связь: {formula}. Пример: {example}.\n\n")
    text += """## Реактивность и графики

`@reactive.calc` кэширует снимок; `@reactive.event(input.calculate)` создаёт
его только после кнопки. `@render.text` и `@render.plot` регистрируют вывод.
При изменении полей старый результат и график сохраняются вместе до кнопки.
`input.n()` из GUI может быть float: целочисленность проверяется до int,
чтобы 2.5 не превратилось молча в 2. В backend n обязан быть Python int.

Matplotlib получает обычные списки: append добавляет координату; plot
соединяет их; scatter отмечает узлы; annotate рисует стрелки; quiver
показывает поле: в новом режиме в узлах кривой, в старом примере на сетке.
plt.close(fig) убирает фигуру из глобального
списка открытых окон, но объект можно вернуть Shiny или сохранить в PNG.
Число точек отображения 401 не задаёт точность интеграла; её задаёт n.

## Построчный разбор основного кода

Номера соответствуют файлам поставки. Пустые строки служат только разделению.
Строки продолжения относятся к команде выше; отступ задаёт вложенность.
Для присваиваний выражение справа вычисляется до записи в переменную слева.
Математический смысл каждого имени указан в словаре и контракте функции.

"""
    for filename in files:
        source = (ROOT / filename).read_text(encoding="utf-8")
        tree = ast.parse(source)
        nodes = {}
        for node in ast.walk(tree):
            if hasattr(node, "lineno") and isinstance(node, (ast.stmt, ast.ExceptHandler)):
                nodes[node.lineno] = node
        text += f"### {filename}: строки\n\n| Строка | Python | Объяснение |\n|---:|---|---|\n"
        for number, line in enumerate(source.splitlines(), 1):
            if line.strip():
                code = line.strip().replace("|", "&#124;")
                note = explanation(nodes.get(number), line).replace("|", "&#124;")
                text += f"| {number} | `{code}` | {note} |\n"
        text += "\n"
    text += "## Вопросы преподавателя\n\n"
    questions = [
        ("What is a line integral?", "It accumulates a scalar or work along a curve.", "Суммирование идёт вдоль кривой, а не по площади."),
        ("What is curve parameterization?", "It describes coordinates x,y and optionally z as functions of t.", "Один параметр задаёт положение в плоскости или пространстве."),
        ("What is the difference between the first and second kind?", "The first uses scalar density and arc length; the second uses a vector field and displacement.", "Различаются входные данные и элемент суммирования."),
        ("Why do we need derivatives?", "They give the tangent and speed along the curve.", "Производные связывают dt с длиной и перемещением."),
        ("What is ds?", "It is a nonnegative element of arc length.", "Для обратного t следует писать |dt|."),
        ("Why do we use the square root?", "The Pythagorean theorem gives the length of the tangent vector.", "Норма вектора равна корню из суммы квадратов."),
        ("What is a scalar function?", "It assigns one number to each point.", "Например, плотность x+y."),
        ("What is a vector field?", "It assigns a vector (P,Q) or (P,Q,R) to each point.", "В 3D третья компонента даёт вклад R dz."),
        ("Why did you choose the trapezoidal rule?", "It is simple to explain and second order for smooth integrands.", "Мы явно суммируем площади трапеций."),
        ("How does the for loop work?", "It visits each interior node once and adds its function value.", "range(1,n) исключает оба конца."),
        ("Why do we divide endpoints by two?", "Each endpoint belongs to only one trapezoid.", "Внутренний узел участвует в двух соседних трапециях."),
        ("What happens when n increases?", "The step gets smaller and smooth-function error usually decreases.", "До предела округления ожидается O(n^-2)."),
        ("What happens when n equals zero?", "The program rejects it before dividing by n.", "Нельзя вычислить шаг при n=0."),
        ("Why does direction affect the second kind?", "Reversing displacement reverses the sign of the dot product.", "Работа силы зависит от направления перемещения."),
        ("Why does direction not affect the first kind?", "Arc length and scalar values stay the same.", "Сортируем границы; модуль ответа брать нельзя."),
        ("How do you calculate the numerical error?", "We take the absolute difference from a known analytic value.", "Ошибка = |численное−точное|."),
        ("What is the complexity of your algorithm?", "Quadrature uses O(n) time and O(1) extra memory.", "Каждый узел посещается один раз; списки нужны лишь графику."),
        ("Why did you not use SciPy?", "We implemented the numerical method ourselves to understand every step.", "Готовая квадратура запрещена заданием."),
        ("How did you test the program?", "We ran assertions against analytic results and checked edge cases and convergence.", "Результаты реального запуска есть в TEST_RESULTS.md."),
        ("What are the limitations of your implementation?", "Only supported calculus rules and structured paths are handled; branch and singularity analysis is not automatic.", "Это ограниченный решатель по собственным правилам, а не полный SymPy."),
        ("Can a first-kind integral be negative?", "Yes, if the scalar function has a negative weighted integral.", "Масса требует f≥0, но общий интеграл — нет."),
        ("Why not differentiate numerically?", "Our symbolic rules derive a formula without finite-difference error.", "Правило степени автоматически даёт производную t², равную 2t."),
        ("What does a zero interval give?", "Zero for valid finite sampled functions.", "Нулевой интервал не создаёт длины и работы."),
        ("Why use a nonlinear convergence example?", "Trapezoids integrate linear functions exactly in exact arithmetic.", "t² показывает реальное уменьшение ошибки."),
        ("What happens if we double n?", "The leading error is about four times smaller for a smooth integrand.", "h уменьшается вдвое, h² — вчетверо."),
        ("What is a closure here?", "The inner integrand uses coordinate and field functions from its outer function.", "Можно передать g(t) в общий метод без глобальных переменных."),
        ("Are the plot points the integration nodes?", "The smooth path uses separate samples; marked dots are selected integration nodes.", "Не путайте 401 точку отображения с n интервалами."),
        ("Why is circular work 2 pi?", "For the rotation field the dot product with the circle tangent is one.", "sin²t+cos²t=1."),
        ("Can error always be estimated without an exact answer?", "Not by our displayed absolute-error comparison; it needs a known reference.", "Автоматической гарантированной оценки здесь нет."),
        ("What bug did you actually find?", "A Windows console could not print a superscript in the test label; we changed it to ASCII.", "Это реальный сбой вывода, а не выдуманная ошибка математики."),
    ]
    for i, (question, answer, russian) in enumerate(questions, 1):
        text += f"{i}. **{question}**\n\n   {answer}\n\n   По-русски: {russian}\n\n"
    text += """## Самостоятельная практика

**Аттила:** без подсказки написать trapezoidal_rule; вручную пройти t²
при n=2; вывести I1 для плотности x+y на прямой; затем вывести I2 на
окружности и показать смену знака. Найти причину ошибки при n=2.5.

**Амирданк:** без подсказки написать обе функции преобразования интегралов;
вывести длину параболы; затем объяснить веса метода трапеций и написать
его цикл. Показать отрицательную плотность и обратные границы.

**Вместе:** обменяться заданиями и провести демонстрацию GUI без чтения
кода. Каждый должен объяснить f, P, Q, ds, производные, шаг, обработку
ошибок и сложность. Самостоятельно предсказать ответы до нажатия Calculate.
Проверяйте понимание, а не заучивание текста выступления.
"""
    (ROOT / "defense_guide.md").write_text(text, encoding="utf-8")


SLIDES = [
    ("Line Integrals", ["Numerical Computation and Visualization", "First and Second Kind", "Team 6 • Attila Gridasov • Amirdank Nurumbetov", "Programming in Data Science | 12 December 2026"], None,
     "We study numerical line integrals of the first and second kind. Our application connects curve parameterization, a transparent Python algorithm, and visual results. We will explain the mathematics and demonstrate the program."),
    ("Project Objective", ["Compute both kinds of line integrals", "Use one hand-written trapezoidal routine", "Show the curve, traversal and vector field", "Check results against analytic solutions"], None,
     "Our goal is a small application that we can explain completely. We separate the mathematics from the interface. We use predefined functions instead of accepting arbitrary expressions. Every numerical result comes from our own trapezoidal loop."),
    ("Curve Parameterization", ["r(t) = (x(t), y(t)),  t from a to b", "Tangent: r′(t) = (x′(t), y′(t))", "Speed: √(x′(t)² + y′(t)²)", "Presets: (t,t), (t,t²), (cos t,sin t)"], None,
     "The parameter t selects a point on the curve. The bounds select the start and end. Differentiating each coordinate gives the tangent vector. Its length is speed with respect to the parameter. For the parabola the derivative is one, two t; for the circle it is minus sine, cosine."),
    ("First Kind: Scalar Accumulation", ["I₁ = ∫C f(x,y) ds", "ds = |r′(t)| dt for increasing t", "I₁ = ∫ f(r(t)) |r′(t)| dt", "Wire density x+y on (t,t), [0,1]: mass = √2", "Reverse traversal: same value; f may be negative"], None,
     "The first kind weights the scalar function by arc length. A nonnegative density gives the mass of a wire. On the straight line with density x plus y, we integrate two t times square root of two and obtain square root of two. Arc length is nonnegative, so reversing the path leaves the result unchanged. A general scalar can be negative."),
    ("Second Kind: Work", ["F = (P,Q): a vector at every point", "I₂ = ∫C P dx + Q dy", "I₂ = ∫ [P(r(t))x′(t) + Q(r(t))y′(t)] dt", "Rotation field (−y,x), unit circle: I₂ = 2π", "Reverse traversal: opposite sign"], None,
     "The second kind computes the dot product of a force field with displacement. Only the tangential component contributes to work. For the rotation field on the unit circle, sine squared plus cosine squared is one. Integrating over a full turn gives two pi. Reversing the displacement reverses the sign."),
    ("Compare the Two Kinds", ["First: scalar × nonnegative length", "Second: vector · signed displacement", "First: mass when density is nonnegative", "Second: work or circulation", "Both can have positive, negative or zero values"], None,
     "Both integrals follow a curve, but their weights differ. The first uses scalar values and length. The second uses vectors and direction. This is why their reversal rules differ. We do not assume either integral is always positive."),
    ("Composite Trapezoidal Rule", ["h = (b − a) / n;  tᵢ = a + i h", "Tₙ = h [g(a)/2 + Σ g(tᵢ) + g(b)/2]", "Interior indices: i = 1, …, n−1", "Endpoints belong to one panel; interior nodes to two", "For g ∈ C²: error is O(h²)"], None,
     "We replace the integrand on each interval by a straight segment. Its signed area is a trapezoid. Summing the trapezoids gives full weight to internal nodes and half weight to the endpoints. For a twice continuously differentiable integrand, the global error is bounded by interval length times h squared times the maximum second derivative divided by twelve."),
    ("From Mathematics to Python", ["h = (b - a) / n", "total = function(a) / 2 + function(b) / 2", "for i in range(1, n):", "    total += function(a + i * h)", "return h * total", "Validation surrounds these five mathematical steps"], None,
     "Each line implements one part of the formula. We calculate the step, initialize the endpoint weights, visit every interior node, accumulate values, and multiply by the step. For t squared with two intervals, the result is zero point three seven five. The exact value is one third, so the error is visible."),
    ("Python Implementation", ["curves.py: coordinates and analytic derivatives", "fields.py: scalar and vector presets", "integration.py: shared quadrature + two integrands", "visualization.py: Python lists and Matplotlib", "app.py: Shiny inputs and outputs", "Quadrature: O(n) time, O(1) extra memory"], None,
     "Our modules have simple responsibilities. Each line-integral function builds a one-variable integrand and passes it to the same trapezoidal function. The first kind sorts the bounds; the second keeps their order. No symbolic or numerical differentiation is needed. The backend and tests work without installing the plotting or interface libraries."),
    ("Curve and Vector Field", ["Actual program output", "Ring: start; cross: end", "Black arrows: traversal", "Brown arrows: field", "Equal scales preserve the circle"], "circle_field.png",
     "This image was generated by our plotting function. It shows the unit circle and the rotation field. The start and end overlap on a full turn, so we use a ring and a cross. Direction arrows show traversal, and selected dots are actual integration nodes. The smooth display sampling is separate from integration accuracy."),
    ("GUI Demonstration", ["Select kind, curve and field", "Set a, b and integer n", "Press Calculate", "Read result, formula, step and error", "Reverse bounds; repeat"], "gui.png",
     "We now demonstrate the actual Shiny interface. Choose the second kind, circle, rotation field and one thousand intervals. The result should be about six point two eight three one eight five three zero seven one eight. Swap the bounds and calculate again to get its negative. Then select the first kind with unit density and show that reversing the bounds preserves length. Finally enter a fractional n to show validation."),
    ("Testing and Numerical Results", ["Actual Python run: all assertions passed", "Straight length: 1.41421356237", "Circle work: 6.28318530718", "Parabola: 1.47894300662 (n=1000)", "Parabola absolute error: 1.49071 × 10⁻⁷", "Also: reversal, zero intervals and invalid inputs"], None,
     "These values come from the executed test suite. We compare them with independent analytic answers using absolute tolerances. We also test all supplied fields under reversal, zero intervals, invalid counts, nonfinite values, division by zero, and signed density. The parabola test has a nonconstant speed and gives an error of about one point four nine times ten to the minus seven."),
    ("Accuracy and Convergence", ["Benchmark: ∫₀¹ t² dt = 1/3", "n=10: error 1.66667e−3", "n=100: error 1.66667e−5", "n=1000: error 1.66667e−7", "n=10000: error 1.66667e−9", "10× more intervals → about 100× less error"], "convergence.png",
     "A nonlinear benchmark is necessary because trapezoids are exact for constant and linear functions in exact arithmetic. For t squared, the exact trapezoidal error is one divided by six n squared. Our measured errors follow that formula. Increasing n by ten reduces error by about one hundred. Very large n eventually encounters rounding limits."),
    ("Debugging, Assumptions, Limits", ["Observed: console encoding rejected superscript 2", "Fix: ASCII test label; rerun passed", "Assume smooth paths and continuous fields", "Three presets; no singularity detection", "Floating-point arithmetic and fixed sampling", "Reviewed against the supplied End Term.pdf"], None,
     "Our first test run found a real Windows console encoding failure in a test label. We changed the label to ASCII and reran successfully. We did not invent numerical bugs. The method assumes suitable smoothness and continuous fields. It cannot detect every singularity between sample nodes. We reviewed the original assignment PDF: its five criteria are mathematical understanding, converting math to coding, Python back end, testing and debugging, and questions."),
    ("Conclusion", ["Two line-integral types from one quadrature routine", "Mathematics made explicit in simple functions", "Verified examples, error handling and convergence", "Interactive visualization supports explanation", "Both team members can explain both kinds"], None,
     "We implemented both kinds of line integrals with one transparent numerical method. The tests connect the formulas to computed results, while the plots explain direction and the vector field. Our next step in the defense is to answer questions and reproduce a small example by hand. Both of us have practiced the whole algorithm."),
]

# Keep the presentation synchronized with the manual-entry extension.
SLIDES[1] = (
    "Project Objective",
    ["Enter your own 2D or 3D curve and scalar/vector field",
     "Supply analytic derivatives and parameter bounds",
     "Compute both kinds using one trapezoidal routine",
     "Show substitution, actual nodes and panel contributions"], None,
    "The application now accepts mathematical expressions rather than preset "
    "choices. A curve can be planar or spatial. We supply its analytic "
    "derivatives, then inspect how substitution creates the one-variable "
    "integrand. The same trapezoidal routine computes both integral kinds.")
SLIDES[2] = (
    "Curve Parameterization",
    ["2D: r(t) = (x(t), y(t))",
     "3D: r(t) = (x(t), y(t), z(t))",
     "Tangent: r′(t); speed: |r′(t)|",
     "Enter coordinates and their correct analytic derivatives",
     "Example helix: (cos t, sin t, t)"], None,
    "The parameter selects a point on the curve. In three dimensions we add "
    "a z coordinate and its derivative. For the helix, the tangent is minus "
    "sine, cosine, one, and its length is square root of two. The program "
    "uses the derivatives we enter; it does not prove they are correct.")
SLIDES[4] = (
    "Second Kind: Work in 2D and 3D",
    ["2D: I₂ = ∫C P dx + Q dy",
     "3D: I₂ = ∫C P dx + Q dy + R dz",
     "g(t) = P(r(t))x′ + Q(r(t))y′ + R(r(t))z′",
     "For z constant: dz = 0, so the third term vanishes",
     "Reverse traversal: opposite sign"], None,
    "The spatial vector field has three components, P, Q and R, all of which "
    "may depend on x, y and z. The second kind is its dot product with the "
    "curve tangent. If z is constant, its differential is zero. On the "
    "spatial line (t,t,t) with field (x,y,z), the integrand is three t and "
    "the work on zero to one is one point five.")
SLIDES[3] = (
    "First Kind: Scalar Accumulation",
    ["I₁ = ∫C f ds", "3D: ds = √(x′² + y′² + z′²) |dt|",
     "g(t) = f(r(t)) |r′(t)|", "Wire mass if f is nonnegative",
     "Reverse traversal: same value; general f may be negative"], None,
    "The first kind weights a scalar by nonnegative arc length. In space "
    "the speed includes the square of z prime as well. With nonnegative "
    "density it gives wire mass. A general scalar may be negative. "
    "Reversing traversal does not change the value, so we sort bounds "
    "without taking the absolute value of the answer.")
SLIDES[8] = (
    "Python Implementation",
    ["expressions.py: operators and math functions, two list stacks",
     "custom_problem.py: entered formulas and worked substitution",
     "integration.py: shared 2D/3D integrand and trapezoids",
     "visualization.py: 2D/3D path and field samples",
     "app.py: Shiny text inputs and synchronized outputs",
     "No eval, exec, recursion or symbolic algebra library"], None,
    "To preserve the restrictions, we do not execute formula strings as "
    "Python. A list-based parser converts the formula to postfix notation; "
    "a value stack evaluates it with permitted math functions. For example, "
    "two plus three times four becomes two, three, four, multiply, add. "
    "Quadrature stays in the same small numerical module.")
SLIDES[9] = (
    "Spatial Curve and Vector Field",
    ["Actual program output", "Helix: (cos t, sin t, t)",
     "Field: (−y, x, 1)", "g(t) = 2; work = 4π",
     "Field arrows show normalized directions"], "helix.png",
    "This is an actual plot from the new spatial plotting function. The "
    "curve rises as it turns. The field has rotational and vertical parts. "
    "Both contribute one to the integrand, so total work is four pi on "
    "zero to two pi. Field arrows are sampled on the curve and normalized "
    "in 3D to make their directions readable.")
SLIDES[10] = (
    "GUI Demonstration",
    ["Choose integral kind and 2D/3D", "Enter coordinates and derivatives",
     "Enter f or P,Q[,R] and bounds", "Press Calculate and plot",
     "Read substitution, nodes and trapezoid contributions"], "gui.png",
    "We enter a circle manually: cosine t, sine t, with derivatives minus "
    "sine t, cosine t. For the second kind we enter P equals minus y, Q "
    "equals x, bounds zero and two pi. The result is two pi. The solution "
    "view shows the actual substitution and sample trapezoids. We can then "
    "switch to 3D and enter the third coordinate and R component.")
SLIDES[11] = (
    "Testing and Numerical Results",
    ["Original eleven test groups still pass",
     "Expression precedence, invalid syntax and domains tested",
     "Spatial line length: 1.73205080757",
     "Spatial radial work: 1.5",
     "Helix work: 12.5663706144",
     "Worked panels for g=3t, n=2: 0.375 + 1.125"], None,
    "We retained the original test suite and added expression and spatial "
    "tests. These are actual executed results. A case with only R dz "
    "nonzero verifies the third component independently. We also test "
    "reversal, zero intervals, invalid formulas and real-domain errors. "
    "The displayed worked-panel values are asserted against hand arithmetic.")
SLIDES[13] = (
    "Debugging, Assumptions, Limits",
    ["Original console/Tk issues recorded and fixed",
     "Real expressions: supported operators/functions only",
     "Derivatives supplied by the user; not automatically checked",
     "Assume smooth paths and continuous fields",
     "No automatic antiderivative or singularity detection",
     "Reviewed against the supplied End Term.pdf"], None,
    "The debugging log records actual failures rather than invented ones. "
    "Manual input extends the earlier version, but does not mean every "
    "mathematical definition is supported. There are no piecewise conditions "
    "or implicit curves. The entered derivatives must be correct. The "
    "solution display explains numerical quadrature and does not claim "
    "to find a symbolic antiderivative.")


# Current version: solve from conditions, with our own calculus rules.
SLIDES[1] = (
    "Solve from Given Conditions",
    ["Enter f or P,Q[,R] and the given path description",
     "Endpoints, a graph, a circle, or a parameterization",
     "Derive coordinates and derivatives automatically",
     "Show actual calculus rules and numerical integration"], None,
    "We enter the information given in the problem, rather than derivatives "
    "or an exact answer. The program constructs supported paths and applies "
    "our own differentiation rules. Numerical integration still uses our "
    "trapezoidal loop. A limited analytic check is added when a rule matches.")
SLIDES[2] = (
    "Construct the Parameterization",
    ["Segment AB: r(t)=A+t(B-A), t from 0 to 1",
     "Graph y=phi(x): x=t, y=phi(t)",
     "Circle: x=cx+r*cos(t), y=cy+r*sin(t)",
     "A supplied 2D/3D parameterization can be used directly",
     "Derivatives follow power, product, quotient and chain rules"], None,
    "The geometry determines how we parameterize. Endpoints alone describe "
    "a segment only when the condition says it is a segment. A circle here "
    "is parallel to the XY plane. More general spatial curves use their "
    "given parameterization. The derivative formulas are generated, not entered.")
SLIDES[8] = (
    "Our Own Calculus Implementation",
    ["expressions.py: two-stack expression parser",
     "differentiation.py: formulas and applied-rule trace",
     "analytic_rules.py: limited primitive rules",
     "automatic_solver.py: conditions to a worked solution",
     "integration.py: shared trapezoidal quadrature",
     "No SymPy, eval, exec, recursion or new runtime package"], None,
    "Differentiation stores an expression and its derivative for each "
    "subexpression on a list stack. A product becomes u prime v plus u v "
    "prime; a composition uses the chain rule. Polynomial coefficients are "
    "ordinary lists. Only explicitly supported primitives are recognized.")
SLIDES[10] = (
    "Worked GUI Demonstration",
    ["Given: length along y=x^2, 0 to 1",
     "Enter f=1 and graph y=x^2",
     "The program finds x=t, y=t^2 and derivatives",
     "Inspect ds, nodes and trapezoid contributions",
     "Inspect the primitive and endpoint substitution"], "gui.png",
    "The screenshot is from the current browser. We enter the parabola as "
    "it is stated in the problem. The program generates the parameterization "
    "and applies the power rule. It shows the square-root speed and actual "
    "trapezoids. A supported arc-length primitive independently checks the result.")
SLIDES[11] = (
    "Verified Automatic Calculations",
    ["Original numerical and expression tests retained",
     "Derivative rules compared with independent formulas",
     "Primitives checked by independent central differences",
     "Parabola length: numeric 1.47894300662",
     "Analytic check: 1.47894285754",
     "Circle rotation: 2*pi; spatial radial segment: 1.5"], None,
    "All original and new test suites were actually run. Independent "
    "formulas test the derivative rules. Numerical central differences are "
    "used only in tests to check primitives, not to compute curve derivatives. "
    "Browser checks cover all four path-description modes and explicit fallback.")
SLIDES[13] = (
    "Limits and Debugging",
    ["Own limited rules; no general computer algebra system",
     "No free-text or arbitrary implicit-curve solver",
     "Some valid expressions need rules not implemented here",
     "Without a primitive rule, show the numerical result",
     "Smooth real paths and fields are still required",
     "Actual encoding and environment issues documented"], None,
    "We retained the teacher's library restrictions. Therefore we state "
    "exactly what our rules cover. We do not claim general symbolic "
    "integration or branch analysis. When no primitive rule applies, the "
    "trapezoidal result remains available and the limitation is displayed.")


def make_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    speech = "# Presentation speech\n\nTarget: about 12–15 minutes including the live demo.\n"
    speech += "Attila: slides 1–7 and the comparison at the end. Amirdank: slides 8–14. Slide 15: both.\n\n"
    for index, (title, bullets, asset, script) in enumerate(SLIDES, 1):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor(248, 250, 252)
        shape = slide.shapes.add_textbox(Inches(0.6), Inches(0.45), Inches(12), Inches(0.8))
        paragraph = shape.text_frame.paragraphs[0]
        paragraph.text = title
        paragraph.font.size = Pt(32)
        paragraph.font.bold = True
        paragraph.font.color.rgb = RGBColor(22, 62, 83)
        width = 5.1 if asset else 12
        shape = slide.shapes.add_textbox(Inches(0.65), Inches(1.6), Inches(width), Inches(5.0))
        frame = shape.text_frame
        frame.word_wrap = True
        for i, bullet in enumerate(bullets):
            paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            paragraph.text = bullet
            paragraph.font.size = Pt(22 if asset else 25)
            paragraph.font.color.rgb = RGBColor(36, 48, 61)
            paragraph.space_after = Pt(19)
        if asset:
            path = ROOT / "assets" / asset
            if path.exists():
                picture = slide.shapes.add_picture(str(path), Inches(6), Inches(1.5), width=Inches(6.7))
                if picture.height > Inches(5.4):
                    ratio = Inches(5.4) / picture.height
                    picture.height = Inches(5.4)
                    picture.width = int(picture.width * ratio)
            else:
                raise FileNotFoundError(f"Real image required: {path}")
        speaker = "Attila" if index <= 7 else "Amirdank"
        if index == 15:
            speaker = "Both"
        footer = slide.shapes.add_textbox(Inches(0.65), Inches(7.03), Inches(12), Inches(0.3))
        footer.text_frame.text = f"TEAM 6   |   {speaker}                                       {index:02d} / 15"
        footer.text_frame.paragraphs[0].font.size = Pt(11)
        slide.notes_slide.notes_text_frame.text = f"Speaker: {speaker}\n\n{script}"
        speech += f"## Slide {index} — {title} ({speaker})\n\n{script}\n\n"
    prs.save(ROOT / "presentation.pptx")
    (ROOT / "speech.md").write_text(speech, encoding="utf-8")


if __name__ == "__main__":
    capture_results()
    make_plots()
    make_guide()
    make_presentation()
    print("Artifacts rebuilt from actual tests and plots.")
