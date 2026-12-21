from Model.Parameter.Parameter import Parameter
from Model.Parameter.Shader import Shader


class GlslTypeMapper:
    """
    A class used to map custom parameter types to their corresponding GLSL types.
    """

    @staticmethod
    def get_glsl_type(param_type: str) -> str:
        """
        Gets the GLSL type corresponding to the given ParamType.
        """
        match param_type:
            case "int":
                return "int"
            case "float" | "angle":
                return "float"
            case "color":
                return "vec4"
            case "parameter_group":
                return None
            case "function":
                return None
            case _:
                raise ValueError(f"Unsupported param type: {param_type}")


class GlslGenerator:
    """
    A class used to generate GLSL code related to functions.   
    """

    @staticmethod
    def get_uniform_name(param_name: str, category: str, prefix: str | None = None) -> str:
        """
        Generates the uniform name for the given parameter name.
        If prefix is provided, it's inserted before the category.
        """
        base_name = f"{category}_{param_name}"
        return f"u_{prefix}_{base_name}" if prefix else f"u_{base_name}"

    @staticmethod
    def get_function_params_uniform_names(function: Shader, prefix: str | None = None) -> list[str]:
        """
        Generates a list of uniform names for the given function's parameters.
        """
        return [GlslGenerator.get_uniform_name(p.name, function.category, prefix) for p in function.uniform_params()]

    @staticmethod
    def generate_param_uniform(param: Parameter, function: Shader, prefix: str | None = None) -> str:
        """
        Generates a GLSL uniform declaration from the given parameter.
        """
        glsl_type = GlslTypeMapper.get_glsl_type(param.type_name)
        if glsl_type is None:
            return ""
        else:
            return f"uniform {glsl_type} {GlslGenerator.get_uniform_name(param.name, function.category, prefix)};"

    @staticmethod
    def generate_function_params_uniforms(function: Shader, prefix: str | None = None) -> str:
        """
        Generates GLSL uniform declarations from the given function's parameters.
        """
        return "\n".join(GlslGenerator.generate_param_uniform(x, function, prefix) for x in function.uniform_params() if x)

    @staticmethod
    def generate_function_args(function: Shader, initial_comma: bool = False, prefix: str | None = None) -> str:
        """
        Generates a string of function arguments to pass to the given function.
        """
        args = ", ".join(GlslGenerator.get_uniform_name(x.name, function.category, prefix) for x in function.uniform_params())
        if args and initial_comma:
            return f", {args}"
        else:
            return args

    @staticmethod
    def _collect_parameters(parameter_group):
        params = []

        for param in parameter_group:
            if param.type_name == "parameter_group":
                params.extend(GlslGenerator._collect_parameters(param))
            else:
                params.append(param)

        return params