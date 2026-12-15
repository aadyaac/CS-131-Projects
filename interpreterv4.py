
from intbase import InterpreterBase, ErrorType
from brewparse import parse_program
from itertools import product

class BrewinException(Exception):
    def __init__(self,tag):
        self.tag = tag

class NamedFunction:
    def __init__(self,name):
        self.name = name

class LambdaClosure:
    def __init__(self, parameters, body, captured):
        self.parameters = parameters
        self.body = body
        self.captured = captured

class Interpreter(InterpreterBase):
    def __init__(self, console_output=True, inp=None, trace_output=False):
        super().__init__(console_output, inp)
        self.trace_output = trace_output
        self.vars = {}
        self.func_def = {}
        self.builtins = {
            "print", "inputi", "inputs",
            "car", "cdr", "cons", "append", "length", 
            "+", "-", "*", "/" 
            ,"==", "!=", "<", "<=" , ">" , ">="
        }
      

    def run(self, program):
        self.vars = {} #start with fresh empty dictionary for Brewin variables
        self.func_def = {} #start with fresh empty dictionary for Brewin functions
        ast = parse_program(program) #parse Brewin program into an AST
        
        #main_func_node = get_the_only_function(ast) (look inside the AST, get the function defintion and check that it is not already defined)
        functions = ast.get("functions") #get the list of functions
        
        for f in functions: #go through functions one by one
            f_name = f.get("name") #read name of the function
            parameter = f.get("args")

            parameter_names = []
            
            for p in parameter:  #go through the parameters one by one
                p_name = p.get("name")

                if p_name in parameter_names:
                    super().error(ErrorType.NAME_ERROR, "duplicate parameter name")

                parameter_names.append(p_name)
            
            num_params = len(parameter)


            if f_name not in self.func_def: #checks the function name against the function names it has already seen
                self.func_def[f_name] = {}
            
            if num_params in self.func_def[f_name]:
                super().error(ErrorType.NAME_ERROR, "function already defined") #says that the function has already been defined
            self.func_def[f_name][num_params] = f
            
                
        if "main" not in self.func_def:
            super().error(ErrorType.NAME_ERROR, "main function not found") #gives an error if the main functin is not found
       
        if 0 not in self.func_def ["main"]:
            super().error(ErrorType.NAME_ERROR,"main function must have 0 parameters!")
        
        main_func_node = self.func_def["main"][0]
        
        # get the AST node containing the expression that must be executed when main runs 
        body_node = main_func_node.get("body") 
        try:
            self.eval_expr(body_node)
        except BrewinException as e:
            super().error(ErrorType.FAULT_ERROR, "uncaught exception: " + e.tag)

    # evaluates an expression and returns the result, e.g., if x is 5, then evaluating 3 + x -> 8 
    def eval_expr(self, expr):
        if expr.elem_type == "int": 
            return expr.get("val")
       
        #retuns string value 
        if expr.elem_type == "string":
            return expr.get("val")
        #if it is boolean
        if expr.elem_type == "bool":
            return expr.get ("val")
        
        #checks if variable is defined and returns the value, otherwise it gives an error
        if expr.elem_type == "qname":
            name = expr.get("name")
            if name in self.vars:
                return self.vars[name]
            if name in self.func_def:
                return NamedFunction(name)

            super().error(ErrorType.NAME_ERROR,"variable or function name not defined")

        if expr.elem_type == "list":
            elements = expr.get("elements")
            list_values = []

            for element in elements:
                list_values.append(self.eval_expr(element))

            return list_values

        if expr.elem_type == "lambda":
            formals = expr.get("formals")
            body = expr.get("body")

            parameter_names = []

            for p in formals:
                p_name = p.get("name")

                if p_name in parameter_names:
                    super().error(ErrorType.NAME_ERROR, "duplicate lambda parameter")

                parameter_names.append(p_name)

            captured_vars = self.vars.copy()

            return LambdaClosure(parameter_names, body, captured_vars)

        #if expression is a throw
        if expr.elem_type == "throw":
            tag_node = expr.get("val")
            tag_value = self.eval_expr(tag_node)
            
            if type(tag_value) != str:
                super().error(ErrorType.TYPE_ERROR, "throw requires a string")

            raise BrewinException(tag_value)

        #if expression is a try
        if expr.elem_type == "try":
            body_node = expr.get("body")
            catchers = expr.get("catchers")

            try:
                return self.eval_expr(body_node)

            except BrewinException as e:
                for catcher in catchers:
                    catch_tag = catcher.get("tag")

                    if catch_tag == e.tag:
                        return self.eval_expr(catcher.get("body"))

                raise
         
        #if expression is a list comprehension
        if expr.elem_type == "comp":
            return self.eval_comprehension(expr)
        
        #checks if AST node is a function call
        if expr.elem_type == "fcall":
            #get the function name and the arguments
            fn_node = expr.get("fn")
            args = expr.get("args")
            
            vals = [] #start with an empty list of argument values
            
            for arg in args: #go through arguments one at a time
                vals.append(self.eval_expr(arg)) #add arguments value to the list
            
            if fn_node.elem_type == "qname":
                func_name = fn_node.get("name")

                if func_name in self.vars:
                    return self.call_value(self.vars[func_name], vals)

                if func_name in self.builtins:
                    return self.call_builtin(func_name, vals)

                return self.call_named_function(func_name, vals)

            func_value = self.eval_expr(fn_node)
            return self.call_value(func_value, vals)

            #if the function is print
            if func_name == "print":
                output = ""
                for v in vals:
                    output += self.translate_value(v)
                super().output(output)
                return True

            #if function is inputi
            if func_name == "inputi":
                if len(args) > 1:
                    super().error(ErrorType.NAME_ERROR,"inputi cannot have more than 1 argument!")
                if len(args) == 1:
                    prompt_value = vals[0]
                    super().output(self.translate_value(prompt_value))
                user_input = super().get_input()

                if user_input is None:
                    return 0
                try:
                    return int(user_input)
                except ValueError: #needed to refer to online python documentation for syntax help for this
                    return 0

            #return function input as a string (inputs)
            if func_name == "inputs":
                if len(args) > 1:
                    super().error(ErrorType.NAME_ERROR,"inputs cannot have more than 1 argument!")
                if len(args) == 1:
                    super().output(self.translate_value(vals[0]))
                user_input = super().get_input()

                if user_input is None:
                    return ""
                else:
                    return user_input
                
            #if function is *
            if func_name == "*":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = vals[0]
                arg2 = vals[1]
                if type(arg1)!= int or type(arg2)!= int: #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1*arg2

            #if function is +
            if func_name == "+":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = vals[0]
                arg2 = vals[1]
                if type(arg1)== int and type(arg2)== int:  #needed to refer to online python documentation for syntax help for this as well
                    return arg1+arg2
                if type(arg1)== str and type(arg2)== str:  
                    return arg1+arg2  
                super().error(ErrorType.TYPE_ERROR,"arguments must both be integers or strings!")
                
        
            #if function is -
            if func_name == "-":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = vals[0]
                arg2 = vals[1]
                if type(arg1)!= int or type(arg2)!= int: #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1-arg2

            #if function is /
            if func_name == "/":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = vals[0]
                arg2 = vals[1]
                if type(arg1)!= int or type(arg2)!= int: #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1//arg2

             #comparision operators
            if func_name == "==":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments")
                arg1 = vals[0]
                arg2 = vals[1]
            
                if type(arg1)!= type(arg2):
                    super().error(ErrorType.TYPE_ERROR,"must be the same type")
            
                if type(arg1) not in (bool,int,str) or type(arg2) not in (bool,int,str):
                    super().error(ErrorType.TYPE_ERROR,"must be one of the following types")
            
                return arg1 == arg2
            
            if func_name == "!=":   
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments")
                arg1 = vals[0]
                arg2 = vals[1]
                        
                if type(arg1)!= type(arg2):
                    super().error(ErrorType.TYPE_ERROR,"must be the same type")
                        
                if type(arg1) not in (bool,int,str) or type(arg2) not in (bool,int,str):
                    super().error(ErrorType.TYPE_ERROR,"must be one of the following types")
                        
                return arg1 != arg2
            
            if func_name == "<":
                if len(args)!= 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments")
                arg1 = vals[0]
                arg2 = vals[1]
            
                if type(arg1)!= type(arg2):
                    super().error(ErrorType.TYPE_ERROR,"must be the same type")
                        
                if type(arg1) not in (int,str) or type(arg2) not in (int,str):
                    super().error(ErrorType.TYPE_ERROR,"must be one of the following types")
                        
                return arg1 < arg2
            
            if func_name == "<=":
                if len(args)!= 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments")
                arg1 = vals[0]
                arg2 = vals[1]
                    
                if type(arg1)!= type(arg2):
                    super().error(ErrorType.TYPE_ERROR,"must be the same type")
                                
                if type(arg1) not in (int,str) or type(arg2) not in (int,str):
                    super().error(ErrorType.TYPE_ERROR,"must be one of the following types")
                                
                return arg1 <= arg2
            
            
            if func_name == ">":
                if len(args)!= 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments")
                arg1 = vals[0]
                arg2 = vals[1]
                            
                if type(arg1)!= type(arg2):
                    super().error(ErrorType.TYPE_ERROR,"must be the same type")
                                        
                if type(arg1) not in (int,str) or type(arg2) not in (int,str):
                    super().error(ErrorType.TYPE_ERROR,"must be one of the following types")
                                        
                return arg1 > arg2
            
            if func_name == ">=":
                if len(args)!= 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments")
                arg1 = vals[0]
                arg2 = vals[1]
                                    
                if type(arg1)!= type(arg2):
                    super().error(ErrorType.TYPE_ERROR,"must be the same type")
                                                
                if type(arg1) not in (int,str) or type(arg2) not in (int,str):
                    super().error(ErrorType.TYPE_ERROR,"must be one of the following types")
                                                
                return arg1 >= arg2

            
            if func_name not in self.func_def:  #if unknown function 
                super().error(ErrorType.NAME_ERROR,"function name is not defined")
                
            num_args = len(vals)

            if num_args not in self.func_def[func_name]:
                super().error(ErrorType.NAME_ERROR, "wrong number of arguments!")
            
            
            func_node = self.func_def[func_name][num_args] #get function node from dictionary using name and number of arguments
            

            new_vars = {}
            params = func_node.get("args")

            for i in range(len(params)):
                param_name = params[i].get("name")
                new_vars[param_name] = vals[i]

            old_vars = self.vars
            self.vars = new_vars
            
            body_node = func_node.get("body") 
            result = self.eval_expr(body_node)
            self.vars = old_vars
            
            return result

        #if expr is if
        if expr.elem_type == "if":
            statement = expr.get("cond")
            statement_value = self.eval_expr(statement)
                
            if type(statement_value) != bool:
                super().error(ErrorType.TYPE_ERROR, "must be a boolean!")
               
            if statement_value == True:
                then_expression = expr.get("then_expr")
                return self.eval_expr(then_expression)
                    
            if statement_value == False:
                else_expression = expr.get("else_expr")
                return self.eval_expr(else_expression)
        
        #if expr is not
        if expr.elem_type == "not":
            operator = expr.get("op1")
            operator_value = self.eval_expr(operator)
                
            if type(operator_value)!= bool:
                super().error(ErrorType.TYPE_ERROR, "operator must be a boolean!")
            return not operator_value
    
        #if expr is a seq node:
        if expr.elem_type == "seq":
            sq_vars = expr.get("vars") #gets list of variable in the seq
            sq_exprs = expr.get("exprs") #gets list of expressions after variables are created
                
            old_vars = self.vars
            self.vars = old_vars.copy()

            try:
                defined_here = set()

                for var in sq_vars: #go through each variable one at a time
                    sq_name = var.get("name") #get the variable name
                
                    sq_val = var.get("val")
                    evaluated_val = self.eval_expr(sq_val)
                 
                    if sq_name in defined_here:
                        super().error(ErrorType.NAME_ERROR,"variable name is already defined")
                
                    defined_here.add(sq_name)
                    self.vars[sq_name] = evaluated_val 
                
                result = None
                
                for expression in sq_exprs:
                    result = self.eval_expr(expression) #evaluate each expression in sequence
            
                return result #returns result of overall sequence

            finally:
                self.vars = old_vars
    
    
    #evaluates a list comprehension
    def eval_comprehension(self, expr):
        generators = expr.get("generators")
        guards = expr.get("guards")
        output_call = expr.get("fn")

        generator_names = []

        #check for duplicate generator variables
        for generator in generators:
            name = generator.get("name")

            if name in generator_names:
                super().error(ErrorType.NAME_ERROR, "duplicate generator name")
        
            generator_names.append(name)

        #evaluate the source lists before introducing generator variables
        source_lists = []

        for generator in generators:
            source_expr = generator.get("val")
            source_value = self.eval_expr(source_expr)

            if type(source_value) != list:
                super().error(ErrorType.TYPE_ERROR, "generator source must be a list")

            source_lists.append(source_value)

        old_vars = self.vars
        results = []

        try:
            #try every combination of generator values
            for combination in product(*source_lists):
                self.vars = old_vars.copy()

                #assign the current generator values
                for i in range(len(generator_names)):
                    name = generator_names[i]
                    self.vars[name] = combination[i]

                #evaluate guards from left to right
                passed = True

                for guard in guards:
                    guard_value = self.eval_expr(guard)

                    if type(guard_value) != bool:
                        super().error(ErrorType.TYPE_ERROR, "guard must be boolean")

                    if guard_value == False:
                        passed = False
                        break

                #evaluate output only if all guards pass
                if passed:
                    result = self.eval_expr(output_call)
                    results.append(result)
        
        finally:
            self.vars = old_vars

        return results




            

        
    



        


    
    #helper for named function calls
    def call_named_function(self, func_name, vals):
        if func_name not in self.func_def:
            super().error(ErrorType.NAME_ERROR, "function not defined")

        num_args = len(vals)

        if num_args not in self.func_def[func_name]:
            super().error(ErrorType.NAME_ERROR, "wrong number of arguments")

        func_node = self.func_def[func_name][num_args]
        params = func_node.get("args")

        new_vars = {}

        for i in range(len(params)):
            param_name = params[i].get("name")
            new_vars[param_name] = vals[i]

        body_node = func_node.get("body")

        return self.run_function_body(body_node, new_vars)
    
    #helper to excecute function bodies
    def run_function_body(self, body_node, new_vars):
        old_vars = self.vars
        self.vars = new_vars

        try:
            result = self.eval_expr(body_node)
            return result

        finally:
            self.vars = old_vars
    
    #lambda execution
    def call_lambda(self,closure,vals):
        if len(vals) != len(closure.parameters):
            super().error(ErrorType.NAME_ERROR, "wrong number of lambda arguments")

        new_vars = closure.captured.copy()

        for i in range(len(closure.parameters)):
            param_name = closure.parameters[i]
            new_vars[param_name] = vals [i]

        return self.run_function_body(closure.body, new_vars)
   
    #calling function values
    def call_value(self,value,vals):
        if isinstance(value, NamedFunction):
            return self.call_named_function(value.name, vals)

        if isinstance(value, LambdaClosure):
            return self.call_lambda(value, vals)

        super().error(ErrorType.TYPE_ERROR, "value is not callable")
        
    #implement built-in functions
    def call_builtin(self, func_name, vals):
        num_args = len(vals)

        if func_name == "print":
            output = ""

            for v in vals:
                output += self.translate_value(v)

            super().output(output)
            return True

        if func_name == "inputi":
            if num_args > 1:
                super().error(ErrorType.NAME_ERROR, "too many arguments")

            if num_args == 1:
                super().output(self.translate_value(vals[0]))

            user_input = super().get_input()

            if user_input is None:
                return 0

            try:
                return int(user_input)
            except (ValueError, TypeError):
                return 0

        if func_name == "inputs":
            if num_args > 1:
                super().error(ErrorType.NAME_ERROR, "too many arguments")

            if num_args == 1:
                super().output(self.translate_value(vals[0]))

            user_input = super().get_input()

            if user_input is None:
                return ""

            return str(user_input)

        if func_name == "car":
            if num_args != 1:
                super().error(ErrorType.NAME_ERROR, "car needs one argument")

            if type(vals[0]) != list:
                super().error(ErrorType.TYPE_ERROR, "car needs a list")

            if len(vals[0]) == 0:
                super().error(ErrorType.FAULT_ERROR, "empty list")

            return vals[0][0]

        if func_name == "cdr":
            if num_args != 1:
                super().error(ErrorType.NAME_ERROR, "cdr needs one argument")

            if type(vals[0]) != list:
                super().error(ErrorType.TYPE_ERROR, "cdr needs a list")

            if len(vals[0]) == 0:
                super().error(ErrorType.FAULT_ERROR, "empty list")

            return vals[0][1:]

        if func_name == "cons":
            if num_args != 2:
                super().error(ErrorType.NAME_ERROR, "cons needs two arguments")

            if type(vals[1]) != list:
                super().error(ErrorType.TYPE_ERROR, "second argument must be a list")

            return [vals[0]] + vals[1]

        if func_name == "append":
            if num_args != 2:
                super().error(ErrorType.NAME_ERROR, "append needs two arguments")

            if type(vals[0]) != list or type(vals[1]) != list:
                super().error(ErrorType.TYPE_ERROR, "append needs two lists")

            return vals[0] + vals[1]

        if func_name == "length":
            if num_args != 1:
                super().error(ErrorType.NAME_ERROR, "length needs one argument")

            if type(vals[0]) != list:
                super().error(ErrorType.TYPE_ERROR, "length needs a list")

            return len(vals[0])

        return self.call_operator(func_name, vals)

    #arithmetic and comparision operators
    def call_operator(self, func_name, vals):
        if len(vals) != 2:
            super().error(ErrorType.NAME_ERROR, "wrong number of arguments")

        arg1 = vals[0]
        arg2 = vals[1]

        if func_name == "+":
            if type(arg1) == int and type(arg2) == int:
                return arg1 + arg2

            if type(arg1) == str and type(arg2) == str:
                return arg1 + arg2

            super().error(ErrorType.TYPE_ERROR, "invalid addition arguments")

        if func_name == "-":
            if type(arg1) != int or type(arg2) != int:
                super().error(ErrorType.TYPE_ERROR, "arguments must be integers")

            return arg1 - arg2

        if func_name == "*":
            if type(arg1) != int or type(arg2) != int:
                super().error(ErrorType.TYPE_ERROR, "arguments must be integers")

            return arg1 * arg2

        if func_name == "/":
            if type(arg1) != int or type(arg2) != int:
                super().error(ErrorType.TYPE_ERROR, "arguments must be integers")

            if arg2 == 0:
                raise BrewinException("div-by-zero")

            return arg1 // arg2

        if func_name == "==" or func_name == "!=":
            if type(arg1) != type(arg2):
                super().error(ErrorType.TYPE_ERROR, "different types")

            if type(arg1) not in (int, str, bool):
                super().error(ErrorType.TYPE_ERROR, "unsupported comparison type")

            if func_name == "==":
                return arg1 == arg2

            return arg1 != arg2

        if func_name in ("<", "<=", ">", ">="):
            if type(arg1) != type(arg2):
                super().error(ErrorType.TYPE_ERROR, "different types")

            if type(arg1) not in (int, str):
                super().error(ErrorType.TYPE_ERROR, "invalid comparison type")

            if func_name == "<":
                return arg1 < arg2

            if func_name == "<=":
                return arg1 <= arg2

            if func_name == ">":
                return arg1 > arg2

            return arg1 >= arg2

        super().error(ErrorType.NAME_ERROR, "unknown operator")
   
   
    #translate value to how Brewin wants it
    def translate_value (self,value):
        if value is True:
            return "#t"
        if value is False:
            return "#f"
        if type(value) == list:
            elements = []

            for item in value:
                elements.append(self.translate_value(item))

            return "{" + " ".join(elements) + "}"
        
        return str(value)

    