
from intbase import InterpreterBase, ErrorType
from brewparse import parse_program

class Interpreter(InterpreterBase):
    def __init__(self, console_output=True, inp=None, trace_output=False):
        super().__init__(console_output, inp)

    def run(self, program):
        self.vars = {} #start with fresh empty dictionary for Brewin variables
        ast = parse_program(program) #parse Brewin program into an AST
        
        #main_func_node = get_the_only_function(ast) (look inside the AST, get the function defintion)
        functions = ast.get("functions")
       
        #check_that_it_is_valid_main(main_func_node) (ensure function is valid)
        if len(functions) != 1:
            super().error(ErrorType.NAME_ERROR, "does not have exactly one function")

        #takes the only function in the AST
        main_func_node = functions[0]
       
        #if function is not main, give an error
        if main_func_node.get("name") != "main":
            super().error(ErrorType.NAME_ERROR, "main function not found")

        #check that the functions does not have parameters
        if main_func_node.get("args") != []:
            super().error(ErrorType.NAME_ERROR,"main function cannot have parameters!")

        # get the AST node containing the expression that must be executed when main runs 
        body_node = main_func_node.get("body") 
        self.eval_expr(body_node)  # run that expression

    # evaluates an expression and returns the result, e.g., if x is 5, then evaluating 3 + x -> 8 
    def eval_expr(self, expr):
        if expr.elem_type == "int": 
            return expr.get("val")
       
        #retuns string value 
        if expr.elem_type == "string":
            return expr.get("val")
        
        #checks if variable is defined and returns the value, otherwise it gives an error
        if expr.elem_type == "qname":
            name = expr.get("name")
            if name not in self.vars:
                super().error(ErrorType.NAME_ERROR,"variable name is not defined")
            else:
                return self.vars[name]
            
        #checks if AST node is a function call
        if expr.elem_type == "fcall":
            #get the function name and the arguments
            fn_node = expr.get("fn")
            func_name= fn_node.get("name")
            args = expr.get("args")

            #if the function is print
            if func_name == "print":
                output = ""
                for arg in args:
                    output += str(self.eval_expr(arg))
                super().output(output)
                return 0

            #if function is inputi
            if func_name == "inputi":
                if len(args) > 1:
                    super().error(ErrorType.NAME_ERROR,"inputi cannot have more than 1 argument!")
                if len(args) == 1:
                    prompt_value = self.eval_expr(args[0])
                    super().output(str(prompt_value))
                user_input = super().get_input()

                if user_input is None:
                    return 0
                try:
                    return int(user_input)
                except ValueError: #needed to refer to online python documentation for syntax help for this
                    return 0
                
            #if function is *
            if func_name == "*":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = self.eval_expr(args[0])
                arg2 = self.eval_expr(args[1])
                if not isinstance(arg1,int) or not isinstance(arg2,int): #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1*arg2

            #if function is +
            if func_name == "+":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = self.eval_expr(args[0])
                arg2 = self.eval_expr(args[1])
                if not isinstance(arg1,int) or not isinstance(arg2,int): #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1+arg2
        
            #if function is -
            if func_name == "-":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = self.eval_expr(args[0])
                arg2 = self.eval_expr(args[1])
                if not isinstance(arg1,int) or not isinstance(arg2,int): #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1-arg2

            #if function is /
            if func_name == "/":
                if len(args) != 2:
                    super().error(ErrorType.NAME_ERROR,"must have exactly 2 arguments!")
                arg1 = self.eval_expr(args[0])
                arg2 = self.eval_expr(args[1])
                if not isinstance(arg1,int) or not isinstance(arg2,int): #needed to refer to online python documentation for syntax help for this as well
                    super().error(ErrorType.TYPE_ERROR,"arguments must both be integers!")
                return arg1//arg2

            #if unknown function  
            if func_name not in ["print", "inputi", "*", "+", "-", "/"]:
                super().error(ErrorType.NAME_ERROR,"function name is not defined")

        #if expr is a seq node:
        if expr.elem_type == "seq":
            sq_vars = expr.get("vars") #gets list of variable in the seq
            sq_exprs = expr.get("exprs") #gets list of expressions after variables are created
                
            for var in sq_vars: #go through each variable one at a time
                sq_name = var.get("name") #get the variable name
                sq_val = var.get("val") #get the value of the variable
                evaluated_val = self.eval_expr(sq_val) #calculates the value of the variable
                if sq_name in self.vars:
                    super().error(ErrorType.NAME_ERROR,"variable name is already defined")
                self.vars[sq_name] = evaluated_val 

            for expr in sq_exprs:
                result = self.eval_expr(expr) #evaluate each expression in sequence
            return result #returns result of overall sequence
