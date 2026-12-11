from typing import (
    Any,
    Dict,
    List,
)

from Model.TypeModel import (
    FloatParamType,
    ParamType,
)


class DynamicAttributes:
    """
    A class for managing dynamic attributes initialized from a dictionary.
    """

    def __init__(self, attributes: Dict[str, Any], mandatory_attrs: List[str]):
        """
        Initialize the instance with given attributes from a dictionary.

        Args:
            attributes (Dict[str, Any]): Dictionary of attributes to set on the instance.
            mandatory_attrs (List[str]): List of attribute names that are mandatory.

        Raises:
            KeyError: If any mandatory attribute is missing from attributes.
        """
        for attr in mandatory_attrs:
            if attr not in attributes:
                raise KeyError(f"Mandatory attribute '{attr}' is missing.")

        for key, value in attributes.items():
            setattr(self, key, value)


class FunctionParam(DynamicAttributes):
    """Information about a parameter used in (shader) functions and how to represent it in the UI."""

    def __init__(self, attributes: Dict[str, Any], param_types: Dict[str, ParamType]):
        """
        Initialize the FunctionParam instance.
        
        Args:
            attributes (Dict[str, Any]): Dictionary of attributes to set on the instance.
            param_types (Dict[str, ParamType]): Dictionary of parameter types to use.
        """

        # Call super to validate and set attributes                          
        super().__init__(
            attributes, mandatory_attrs=[
                'name',
                'display_name',
                'param_type',
                'default',
            ]
        )

        # Convert param_type to ParamType instance 
        self.param_type = param_types.get(self.param_type, FloatParamType())

        # Convert default value
        try:
            self.default = self.param_type.convert(self.default, attributes)
        except Exception as e:
            raise ValueError(f"Failed to convert default value for parameter '{self.name}': {str(e)}") from e


class ParamGroup:
    """Represents a group of related parameters."""

    def __init__(self, display_name: str = ""):
        self.display_name = display_name
        self.params = []  # Will be populated with FunctionParam instances


class FunctionInfo(DynamicAttributes):
    """Contains information about a function, including its parameters."""

    def __init__(self, attributes: Dict[str, Any], param_types: Dict[str, ParamType], category: str = None):
        """
        Initialize the FunctionInfo instance.
        
        Args:
            attributes (Dict[str, Any]): Dictionary of attributes to set on the instance.
            param_types (Dict[str, ParamType]): Dictionary of parameter types to use.
            category (str): Optional category for this function.
        """
        super().__init__(
            attributes, mandatory_attrs=[
                'display_name',
                'params',
            ]
        )

        self.category = category

        # Convert params to FunctionParam instances
        self.params = [FunctionParam(param, param_types) for param in self.params]

        # Create parameter groups if defined
        self.param_groups = []
        param_name_to_param = {p.name: p for p in self.params}
        grouped_params = set()

        # Create groups from param_groups array if it exists
        if 'param_groups' in attributes:
            for group_info in attributes['param_groups']:
                group = ParamGroup(group_info['display_name'])
                group.params = [param_name_to_param[name] for name in group_info['params']]
                grouped_params.update(group_info['params'])
                self.param_groups.append(group)

        # Create "Parameters" group for ungrouped parameters
        ungrouped_params = [p for p in self.params if p.name not in grouped_params]
        if ungrouped_params or not self.param_groups:  # Add Parameters group if there are ungrouped params or no groups at all
            group = ParamGroup()
            group.params = ungrouped_params
            self.param_groups.append(group)
