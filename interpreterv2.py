
from intbase import InterpreterBase, ErrorType
from brewparse import parse_program

class Interpreter(InterpreterBase):
    def __init__(self, console_output=True, inp=None, trace_output=False):
        super().__init__(console_output, inp)

    def run(self, program):
        self.vars = {} #start with fresh empty dictionary for Brewin variables
        self.func_def = {} #start with fresh empty dictionary for Brewin functions
        ast = parse_program(program) #parse Brewin program into an AST
        
        #main_func_node = get_the_only_function(ast) (look inside the AST, get the function defintion and check that it is not already defined)
        functions = ast.get("functions") #get the list of functions
        for f in functions: #g through functions one by one
            f_name = f.get("name") #read name of the function
            if f_name in self.func_def: #checks the function name against the function names it has already seen
                super().error(ErrorType.NAME_ERROR,"function name is already defined") #says that the function has already been defined
            self.func_def[f_name] = f #adds function name to the list of function names it has already seen
            
            
            parameter_names = []        #start with an empty list of parameter names
            parameter = f.get("args")   #get the parameters of the function 
            for p in parameter:         #go through the parameters one by one
                    p_name = p.get("name") #reads each parameters name
                    if p_name in parameter_names: #checks the parameter name against the list of parameter names it has already seen
                        super().error(ErrorType.NAME_ERROR, "parameter name has already been defined, not unique") #says that the parameter has already been defined
                    parameter_names.append(p_name) #adds the parameter name to the list of parameters it has already seen

        #takes the only function in the AST
        main_func_node = self.func_def.get("main") #get the main function from the dictionary
        if main_func_node is None: #if the main function is not found
            super().error(ErrorType.NAME_ERROR, "main function not found") #gives an error if the main functin is not found
       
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
        #if it is boolean
        if expr.elem_type == "bool":
            return expr.get ("val")
        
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
            
            vals = [] #start with an empty list of argument values
            for arg in args: #go through arguments one at a time
                vals.append(self.eval_expr(arg)) #add arguments value to the list
            if func_name in self.vars: #checks the function name against the function names it has already seen
                super().error(ErrorType.TYPE_ERROR,"function name is already defined") #says that the function has already been defined
                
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
                
            func_node = self.func_def.get(func_name)
            if len(vals) != len(func_node.get("args")): 
                super().error(ErrorType.NAME_ERROR, "wrong number of arguments!")
                                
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
            defined_here = set()

            for var in sq_vars: #go through each variable one at a time
                sq_name = var.get("name") #get the variable name
                sq_val = var.get("val") #get the value of the variable
                evaluated_val = self.eval_expr(sq_val) #calculates the value of the variable
                 
                if sq_name in defined_here:
                    super().error(ErrorType.NAME_ERROR,"variable name is already defined")
                defined_here.add(sq_name)
                self.vars[sq_name] = evaluated_val 
                
            for expr in sq_exprs:
                result = self.eval_expr(expr) #evaluate each expression in sequence
            self.vars = old_vars
            return result #returns result of overall sequence
        

    #translate value to how Brewin wants it
    def translate_value (self,value):
        if value is True:
            return "#t"
        if value is False:
            return "#f"
        return str(value)

    