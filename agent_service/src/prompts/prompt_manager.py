import importlib
from typing import Any


class PromptModule:
    """
    A wrapper for individual prompt modules (description, instructions, etc.).
    """
    
    def __init__(self, version: int, prompt_type: str):
        """
        Initialize the PromptModule.
        
        Args:
            version: The version number of the prompt
            prompt_type: The prompt type/category (e.g., "description", "instructions")
        """
        self.version = version
        self.prompt_type = prompt_type
        self._module = None
        self._load_module()
    
    def _load_module(self):
        """Load the appropriate module based on version and prompt type."""
        # Try different import paths depending on how the script is run
        possible_paths = [
            f"src.prompts.{self.prompt_type}.v{self.version}",  # From project root
            f"prompts.{self.prompt_type}.v{self.version}",      # From src directory
            f"{self.prompt_type}.v{self.version}",              # From prompts directory
            f".{self.prompt_type}.v{self.version}",             # Relative import from prompts
        ]
        
        last_error = None
        for module_path in possible_paths:
            try:
                if module_path.startswith('.'):
                    # Use relative import - only if __package__ is defined
                    if __package__:
                        self._module = importlib.import_module(module_path, package=__package__)
                    else:
                        # Skip relative import if package is not defined
                        continue
                else:
                    # Use absolute import
                    self._module = importlib.import_module(module_path)
                return  # Success, exit the method
            except (ImportError, TypeError) as e:
                last_error = e
                continue
        
        # If we get here, all import attempts failed
        raise ImportError(
            f"Could not load prompt module for version {self.version} "
            f"and prompt type '{self.prompt_type}'. "
            f"Tried paths: {possible_paths}. "
            f"Last error: {last_error}"
        )
    
    def __getattr__(self, name: str) -> Any:
        """
        Dynamically access attributes from the loaded module.
        
        Args:
            name: The attribute name to access (e.g., "SEARCH_QUERIES_SYSTEM")
            
        Returns:
            The attribute value from the loaded module
            
        Raises:
            AttributeError: If the attribute doesn't exist in the module
        """
        if self._module is None:
            raise RuntimeError("Module not loaded properly")
        
        try:
            return getattr(self._module, name)
        except AttributeError:
            raise AttributeError(
                f"'{name}' not found in {self.prompt_type} v{self.version} module. "
                f"Available attributes: {[attr for attr in dir(self._module) if not attr.startswith('_')]}"
            )
    
    def list_available_attributes(self) -> list[str]:
        """
        List all available attributes in the loaded module.
        
        Returns:
            List of attribute names that don't start with underscore
        """
        if self._module is None:
            raise RuntimeError("Module not loaded properly")
        
        return [attr for attr in dir(self._module) if not attr.startswith('_')]


class PromptManager:
    """
    A dynamic prompt manager that loads both description and instructions prompts by default.
    
    Usage:
        # Same version for both
        prompt_manager = PromptManager(version=1)
        
        # Different versions
        prompt_manager = PromptManager(description_version=1, instructions_version=2)
        
        # Mix of default and specific versions
        prompt_manager = PromptManager(version=1, instructions_version=2)
        
        # Access prompts
        system_prompt = prompt_manager.description.SEARCH_QUERIES_SYSTEM
        instructions = prompt_manager.instructions.SEARCH_QUERIES_SYSTEM
    """
    
    def __init__(self, version: int = None, description_version: int = None, instructions_version: int = None):
        """
        Initialize the PromptManager.
        
        Args:
            version: The default version number for both prompts (used if specific versions not provided)
            description_version: Specific version for description prompts (overrides version)
            instructions_version: Specific version for instructions prompts (overrides version)
            
        Raises:
            ValueError: If no version is provided for either prompt type
        """
        # Determine versions to use
        desc_ver = description_version if description_version is not None else version
        inst_ver = instructions_version if instructions_version is not None else version
        
        if desc_ver is None:
            raise ValueError("Must provide either 'version' or 'description_version'")
        if inst_ver is None:
            raise ValueError("Must provide either 'version' or 'instructions_version'")
        
        self.version = version
        self.description_version = desc_ver
        self.instructions_version = inst_ver
        
        self.description = PromptModule(desc_ver, "description")
        self.instructions = PromptModule(inst_ver, "instructions")
    
    def get_module_info(self) -> dict:
        """
        Get information about the loaded modules.
        
        Returns:
            Dictionary containing information about both description and instructions modules
        """
        return {
            "default_version": self.version,
            "description": {
                "version": self.description_version,
                "module_path": f"src.prompts.description.v{self.description_version}",
                "available_attributes": self.description.list_available_attributes()
            },
            "instructions": {
                "version": self.instructions_version,
                "module_path": f"src.prompts.instructions.v{self.instructions_version}",
                "available_attributes": self.instructions.list_available_attributes()
            }
        }
    
    def __repr__(self) -> str:
        """String representation of the PromptManager."""
        if self.version is not None:
            if self.description_version == self.instructions_version == self.version:
                return f"PromptManager(version={self.version})"
            else:
                parts = [f"version={self.version}"]
                if self.description_version != self.version:
                    parts.append(f"description_version={self.description_version}")
                if self.instructions_version != self.version:
                    parts.append(f"instructions_version={self.instructions_version}")
                return f"PromptManager({', '.join(parts)})"
        else:
            return f"PromptManager(description_version={self.description_version}, instructions_version={self.instructions_version})"


if __name__ == "__main__":    
    # Same version for both
    # PromptManager can be used to load both description and instructions prompts
    # It can be used to load different versions of the same prompt

    # Load version 1 of all the prompts
    prompt_manager1 = PromptManager(version=1)
    # Load version 1 of the description prompt and version 2 of the instructions prompt
    # prompt_manager2 = PromptManager(description_version=1, instructions_version=2)
    
    import json
    info = prompt_manager1.get_module_info()
    print(json.dumps(info, indent=2))