"""
Unified Semantic Model for LUMINA System
Consolidates schema structure, pharmaceutical domain knowledge, business rules, and semantic mappings
into a single, configuration-based system with hot-reload capability.
"""

import os
import yaml
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, field
from pathlib import Path
import logging
from datetime import datetime

# Set up logging
logger = logging.getLogger(__name__)


@dataclass
class ColumnDefinition:
    """Enhanced column definition with business context"""
    name: str
    data_type: str
    primary_key: bool = False
    foreign_key: bool = False
    nullable: bool = True
    valid_values: Optional[List[str]] = None
    range: Optional[Dict[str, float]] = None
    description: Optional[str] = None


@dataclass
class TableDefinition:
    """Table definition with columns and metadata"""
    name: str
    layer: str
    columns: Dict[str, ColumnDefinition]
    description: Optional[str] = None
    base_table: Optional[str] = None  # For views


@dataclass
class TableRelationship:
    """Defines relationships between tables"""
    from_table: str
    to_table: str
    join_type: str
    join_condition: str
    business_purpose: str


@dataclass
class KPIDefinition:
    """KPI definition with formula and targets"""
    name: str
    description: str
    formula: str
    target: str
    frequency: str
    alert_threshold: Optional[float] = None
    unit: Optional[str] = None
    trend_direction: Optional[str] = None


@dataclass
class ColumnContext:
    """Complete context for a column including domain and business information"""
    column_def: ColumnDefinition
    domain_context: List[str] = field(default_factory=list)
    business_rules: List[str] = field(default_factory=list)
    visualization_hint: Optional[str] = None
    regulatory_context: Optional[str] = None
    description: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of configuration validation"""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    file_path: Optional[str] = None


class ConfigurationValidator:
    """Validates configuration files for syntax and consistency"""
    
    def validate_yaml_syntax(self, file_path: str) -> ValidationResult:
        """Validate YAML syntax and structure"""
        result = ValidationResult(is_valid=True, file_path=file_path)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                yaml.safe_load(file)
        except yaml.YAMLError as e:
            result.is_valid = False
            result.errors.append(f"YAML syntax error: {str(e)}")
        except FileNotFoundError:
            result.is_valid = False
            result.errors.append(f"Configuration file not found: {file_path}")
        except Exception as e:
            result.is_valid = False
            result.errors.append(f"Error reading file: {str(e)}")
            
        return result
    
    def validate_cross_references(self, all_configs: Dict[str, Dict]) -> ValidationResult:
        """Validate cross-file references and consistency"""
        result = ValidationResult(is_valid=True)
        
        # Get available schema elements
        schema_config = all_configs.get('schema_structure', {})
        available_columns = set()
        
        # Collect all column names from all tables/views
        layers = schema_config.get('layers', {})
        for layer_name, layer_data in layers.items():
            # Handle tables
            tables = layer_data.get('tables', {})
            if isinstance(tables, dict):
                for table_name, table_data in tables.items():
                    columns = table_data.get('columns', {})
                    if isinstance(columns, dict):
                        for column_name in columns.keys():
                            available_columns.add(column_name)
            
            # Handle views
            views = layer_data.get('views', {})
            if isinstance(views, dict):
                for view_name, view_data in views.items():
                    columns = view_data.get('columns', {})
                    if isinstance(columns, dict):
                        for column_name in columns.keys():
                            available_columns.add(column_name)
        
        # Validate semantic mappings references
        mappings_config = all_configs.get('semantic_mappings', {})
        column_mappings = mappings_config.get('column_mappings', {})
        if isinstance(column_mappings, dict):
            for column_name, mapping_data in column_mappings.items():
                if column_name not in available_columns:
                    result.warnings.append(f"Column mapping references unknown column: {column_name}")
        
        return result


class EnvironmentManager:
    """Manages environment-specific configuration overrides"""
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.environments_path = os.path.join(config_path, "environments")
    
    def detect_environment(self) -> str:
        """Detect current environment from environment variables or default to 'dev'"""
        return os.getenv('LUMINA_ENV', 'dev').lower()
    
    def load_environment_overrides(self, env_name: str) -> Dict[str, Any]:
        """Load environment-specific overrides"""
        override_file = os.path.join(self.environments_path, f"{env_name}_overrides.yaml")
        
        if not os.path.exists(override_file):
            logger.info(f"No environment overrides found for {env_name}")
            return {}
        
        try:
            with open(override_file, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file) or {}
        except Exception as e:
            logger.error(f"Error loading environment overrides for {env_name}: {e}")
            return {}
    
    def merge_configurations(self, base_config: Dict, overrides: Dict) -> Dict:
        """Merge base configuration with environment overrides"""
        def deep_merge(base: Dict, override: Dict) -> Dict:
            """Recursively merge dictionaries"""
            result = base.copy()
            for key, value in override.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result
        
        return deep_merge(base_config, overrides)


class UnifiedSemanticModel:
    """
    Unified semantic model that consolidates schema structure, pharmaceutical domain knowledge,
    business rules, and semantic mappings into a single, configuration-based system.
    """
    
    def __init__(self, config_path: str = "backend/semantic/config"):
        """Initialize the unified semantic model with configuration loading"""
        self.config_path = Path(config_path)
        self.validator = ConfigurationValidator()
        self.environment_manager = EnvironmentManager(str(self.config_path))
        
        # Configuration data
        self.schema_structure: Dict[str, Any] = {}
        self.pharmaceutical_domain: Dict[str, Any] = {}
        self.business_rules: Dict[str, Any] = {}
        self.semantic_mappings: Dict[str, Any] = {}
        
        # Processed data structures
        self.tables: Dict[str, TableDefinition] = {}
        self.columns: Dict[str, ColumnDefinition] = {}
        self.kpis: Dict[str, KPIDefinition] = {}
        self.relationships: List[TableRelationship] = []
        
        # Load all configurations
        self.load_all_configurations()
        self._process_configurations()
    
    def load_all_configurations(self) -> None:
        """Load and merge all configuration files with environment overrides"""
        try:
            # Load base configurations
            base_configs = {
                'schema_structure': self._load_yaml_file('complete_schema_structure.yaml'),
                'pharmaceutical_domain': self._load_yaml_file('pharmaceutical_domain.yaml'),
                'business_rules': self._load_yaml_file('business_rules.yaml'),
                'semantic_mappings': self._load_yaml_file('semantic_mappings.yaml')
            }
            
            # Load environment overrides
            current_env = self.environment_manager.detect_environment()
            env_overrides = self.environment_manager.load_environment_overrides(current_env)
            
            # Merge configurations with environment overrides
            for config_name, base_config in base_configs.items():
                if config_name in env_overrides:
                    merged_config = self.environment_manager.merge_configurations(
                        base_config, env_overrides[config_name]
                    )
                    setattr(self, config_name, merged_config)
                else:
                    setattr(self, config_name, base_config)
            
            # Validate configurations
            self._validate_configurations(base_configs)
            
            logger.info(f"Successfully loaded configurations for environment: {current_env}")
            
        except Exception as e:
            logger.error(f"Error loading configurations: {e}")
            raise
    
    def _load_yaml_file(self, filename: str) -> Dict[str, Any]:
        """Load a single YAML configuration file"""
        file_path = self.config_path / filename
        
        if not file_path.exists():
            logger.warning(f"Configuration file not found: {file_path}")
            return {}
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return yaml.safe_load(file) or {}
        except Exception as e:
            logger.error(f"Error loading {filename}: {e}")
            return {}
    
    def _validate_configurations(self, configs: Dict[str, Dict]) -> None:
        """Validate all configurations for syntax and consistency"""
        all_valid = True
        
        # Validate YAML syntax for each file
        config_file_mapping = {
            'schema_structure': 'complete_schema_structure.yaml',
            'pharmaceutical_domain': 'pharmaceutical_domain.yaml',
            'business_rules': 'business_rules.yaml',
            'semantic_mappings': 'semantic_mappings.yaml'
        }
        
        for config_name in configs.keys():
            filename = config_file_mapping.get(config_name, f"{config_name}.yaml")
            file_path = self.config_path / filename
            result = self.validator.validate_yaml_syntax(str(file_path))
            
            if not result.is_valid:
                logger.error(f"Validation failed for {config_name}: {result.errors}")
                all_valid = False
            elif result.warnings:
                logger.warning(f"Validation warnings for {config_name}: {result.warnings}")
        
        # Validate cross-references
        cross_ref_result = self.validator.validate_cross_references(configs)
        if not cross_ref_result.is_valid:
            logger.error(f"Cross-reference validation failed: {cross_ref_result.errors}")
            all_valid = False
        elif cross_ref_result.warnings:
            logger.warning(f"Cross-reference warnings: {cross_ref_result.warnings}")
        
        if not all_valid:
            raise ValueError("Configuration validation failed")
    
    def _process_configurations(self) -> None:
        """Process raw configurations into structured data objects"""
        self._process_schema_structure()
        self._process_business_rules()
        self._process_relationships()
    
    def _process_schema_structure(self) -> None:
        """Process schema structure into table and column definitions"""
        
        # Process column definitions from the dedicated section
        column_definitions = self.schema_structure.get('column_definitions', {})
        for col_name, col_data in column_definitions.items():
            self.columns[col_name] = ColumnDefinition(
                name=col_name,
                data_type=col_data.get('data_type', 'VARCHAR'),
                primary_key=col_data.get('primary_key', False),
                foreign_key=col_data.get('foreign_key', False),
                nullable=col_data.get('nullable', True),
                valid_values=col_data.get('valid_values'),
                range=col_data.get('range'),
                description=col_data.get('description')
            )
        
        # Process layers and tables
        layers = self.schema_structure.get('layers', {})
        
        for layer_name, layer_data in layers.items():
            # Process tables - handle both dict and list formats
            tables_data = layer_data.get('tables', {})
            if isinstance(tables_data, dict):
                for table_name, table_data in tables_data.items():
                    columns = {}
                    for col_name, col_data in table_data.get('columns', {}).items():
                        columns[col_name] = ColumnDefinition(
                            name=col_name,
                            data_type=col_data.get('type', 'VARCHAR'),
                            primary_key=col_data.get('primary_key', False),
                            foreign_key=col_data.get('foreign_key', False),
                            nullable=col_data.get('nullable', True),
                            valid_values=col_data.get('valid_values'),
                            range=col_data.get('range'),
                            description=col_data.get('description')
                        )
                        # Also add to global columns dict if not already there
                        if col_name not in self.columns:
                            self.columns[col_name] = columns[col_name]
                    
                    self.tables[f"{layer_name}.{table_name}"] = TableDefinition(
                        name=table_name,
                        layer=layer_name,
                        columns=columns,
                        description=table_data.get('description')
                    )
            elif isinstance(tables_data, list):
                # Handle list format (empty lists for layers without tables)
                logger.debug(f"Layer {layer_name} has no tables (list format)")
            
            # Process views - handle both dict and list formats
            views_data = layer_data.get('views', {})
            if isinstance(views_data, dict):
                for view_name, view_data in views_data.items():
                    columns = {}
                    for col_name, col_data in view_data.get('columns', {}).items():
                        columns[col_name] = ColumnDefinition(
                            name=col_name,
                            data_type=col_data.get('type', 'VARCHAR'),
                            primary_key=col_data.get('primary_key', False),
                            foreign_key=col_data.get('foreign_key', False),
                            nullable=col_data.get('nullable', True),
                            valid_values=col_data.get('valid_values'),
                            range=col_data.get('range'),
                            description=col_data.get('description')
                        )
                        # Also add to global columns dict if not already there
                        if col_name not in self.columns:
                            self.columns[col_name] = columns[col_name]
                    
                    self.tables[f"{layer_name}.{view_name}"] = TableDefinition(
                        name=view_name,
                        layer=layer_name,
                        columns=columns,
                        description=view_data.get('description'),
                        base_table=view_data.get('base_table')
                    )
            elif isinstance(views_data, list):
                # Handle list format (empty lists for layers without views)
                logger.debug(f"Layer {layer_name} has no views (list format)")
        
        logger.info(f"Processed {len(self.columns)} column definitions and {len(self.tables)} tables/views")
    
    def _process_business_rules(self) -> None:
        """Process business rules into KPI definitions"""
        kpis_data = self.business_rules.get('kpis', {})
        
        for kpi_name, kpi_data in kpis_data.items():
            self.kpis[kpi_name] = KPIDefinition(
                name=kpi_data.get('name', kpi_name),
                description=kpi_data.get('description', ''),
                formula=kpi_data.get('formula', ''),
                target=kpi_data.get('target', ''),
                frequency=kpi_data.get('frequency', ''),
                alert_threshold=kpi_data.get('alert_threshold'),
                unit=kpi_data.get('unit'),
                trend_direction=kpi_data.get('trend_direction')
            )
    
    def _process_relationships(self) -> None:
        """Process table relationships"""
        relationships_data = self.schema_structure.get('relationships', [])
        
        for rel_data in relationships_data:
            self.relationships.append(TableRelationship(
                from_table=rel_data.get('from_table', ''),
                to_table=rel_data.get('to_table', ''),
                join_type=rel_data.get('join_type', 'INNER JOIN'),
                join_condition=rel_data.get('join_condition', ''),
                business_purpose=rel_data.get('business_purpose', '')
            ))
    
    # Schema operations
    def get_table_info(self, table_name: str) -> Optional[TableDefinition]:
        """Get table definition by name"""
        # Try exact match first
        if table_name in self.tables:
            return self.tables[table_name]
        
        # Try partial match (table name without layer)
        for full_name, table_def in self.tables.items():
            if table_def.name == table_name:
                return table_def
        
        return None
    
    def get_column_info(self, column_name: str) -> Optional[ColumnDefinition]:
        """Get column definition by name"""
        return self.columns.get(column_name)
    
    def get_valid_values(self, column_name: str) -> List[str]:
        """Get valid values for a column"""
        column = self.get_column_info(column_name)
        return column.valid_values if column and column.valid_values else []
    
    def get_main_table_full_name(self) -> str:
        """Get fully qualified main table name"""
        main_table = self.schema_structure.get('main_table', {})
        return main_table.get('full_name', 'PUBLISH_LAYER.DEVIATION_AGGREGATION_DATA')
    
    def get_layer_tables(self, layer_name: str) -> List[str]:
        """Get all tables/views in a layer"""
        layer_data = self.schema_structure.get('layers', {}).get(layer_name, {})
        tables = list(layer_data.get('tables', {}).keys())
        views = list(layer_data.get('views', {}).keys())
        return tables + views
    
    # Domain knowledge operations
    def get_regulatory_framework(self, framework: str) -> Optional[Dict[str, Any]]:
        """Get regulatory framework information"""
        frameworks = self.pharmaceutical_domain.get('regulatory_frameworks', {})
        return frameworks.get(framework)
    
    def get_risk_classification(self, classification: str) -> Optional[Dict[str, Any]]:
        """Get risk classification information"""
        classifications = self.pharmaceutical_domain.get('risk_classifications', {})
        return classifications.get(classification)
    
    def get_lifecycle_stage(self, stage: str) -> Optional[Dict[str, Any]]:
        """Get deviation lifecycle stage information"""
        lifecycle = self.pharmaceutical_domain.get('deviation_lifecycle', {})
        return lifecycle.get(stage)
    
    def get_manufacturing_process(self, process: str) -> Optional[Dict[str, Any]]:
        """Get manufacturing process information"""
        processes = self.pharmaceutical_domain.get('manufacturing_processes', {})
        return processes.get(process)
    
    # Business rules operations
    def get_kpi_definition(self, kpi_name: str) -> Optional[KPIDefinition]:
        """Get KPI definition"""
        return self.kpis.get(kpi_name)
    
    def get_threshold(self, threshold_name: str) -> Optional[Dict[str, Any]]:
        """Get threshold definition"""
        thresholds = self.business_rules.get('thresholds', {})
        return thresholds.get(threshold_name)
    
    def get_calculation(self, calc_name: str) -> Optional[Dict[str, Any]]:
        """Get calculation definition"""
        calculations = self.business_rules.get('calculations', {})
        return calculations.get(calc_name)
    
    # Integrated operations
    def get_column_context(self, column_name: str) -> Optional[ColumnContext]:
        """Get complete context for a column including domain and business information"""
        column_def = self.get_column_info(column_name)
        if not column_def:
            return None
        
        # Get semantic mapping for this column
        mappings = self.semantic_mappings.get('column_mappings', {})
        mapping = mappings.get(column_name, {})
        
        return ColumnContext(
            column_def=column_def,
            domain_context=mapping.get('domain_context', []),
            business_rules=mapping.get('business_rules', []),
            visualization_hint=mapping.get('visualization_hint'),
            regulatory_context=mapping.get('regulatory_context'),
            description=mapping.get('description')
        )
    
    def get_query_pattern(self, pattern_type: str, pattern_name: str) -> Optional[str]:
        """Get predefined query pattern"""
        patterns = self.semantic_mappings.get('query_patterns', {})
        pattern_category = patterns.get(pattern_type, {})
        pattern_data = pattern_category.get(pattern_name, {})
        return pattern_data.get('template')
    
    def get_visualization_hint(self, column_name: str) -> Optional[str]:
        """Get visualization hint for a column"""
        context = self.get_column_context(column_name)
        return context.visualization_hint if context else None
    
    def get_business_concepts(self) -> Dict[str, str]:
        """Get business concepts mapping for backward compatibility"""
        return {
            "deviations": self.get_main_table_full_name(),
            "capa": "CAPA_AGGREGATION_DATA"
        }
    
    def suggest_table_for_concept(self, concept: str) -> str:
        """Suggest best table for a business concept"""
        concept_mapping = self.get_business_concepts()
        return concept_mapping.get(concept.lower(), self.get_main_table_full_name())
    
    # Backward compatibility methods
    @property
    def database(self) -> str:
        """Get database name for backward compatibility"""
        return self.schema_structure.get('database', 'DEVIATIONS_DEV')
    
    @property
    def layers(self) -> Dict[str, Any]:
        """Get layers information for backward compatibility"""
        return self.schema_structure.get('layers', {})
    
    @property
    def main_table(self) -> Dict[str, Any]:
        """Get main table information for backward compatibility"""
        return self.schema_structure.get('main_table', {})
    
    @property
    def key_columns(self) -> List[str]:
        """Get key columns list for backward compatibility"""
        main_table_name = self.main_table.get('name', 'DEVIATION_AGGREGATION_DATA')
        table_def = self.get_table_info(main_table_name)
        if table_def:
            return list(table_def.columns.keys())
        return []
    
    @property
    def valid_values(self) -> Dict[str, List[str]]:
        """Get valid values mapping for backward compatibility"""
        result = {}
        for col_name, col_def in self.columns.items():
            if col_def.valid_values:
                result[col_name] = col_def.valid_values
        return result
    
    @property
    def business_concepts(self) -> Dict[str, Dict[str, str]]:
        """Get business concepts for backward compatibility"""
        concepts = {}
        for concept, table in self.get_business_concepts().items():
            concepts[concept] = {
                "primary_table": table,
                "description": f"{concept.title()} data and analysis"
            }
        return concepts
    
    # Enhanced domain knowledge properties for backward compatibility
    @property
    def domain_knowledge(self) -> Dict[str, Any]:
        """Get domain knowledge for backward compatibility"""
        return self.pharmaceutical_domain
    
    @property
    def enhanced_columns(self) -> Dict[str, ColumnContext]:
        """Get enhanced column definitions for backward compatibility"""
        result = {}
        for col_name in self.columns.keys():
            context = self.get_column_context(col_name)
            if context:
                result[col_name] = context
        return result
    
    @property
    def business_rules_data(self) -> Dict[str, Any]:
        """Get business rules data for backward compatibility"""
        return self.business_rules
    
    @property
    def kpi_definitions(self) -> Dict[str, Dict[str, Any]]:
        """Get KPI definitions for backward compatibility"""
        return self.business_rules.get('kpis', {})
    
    @property
    def query_patterns(self) -> Dict[str, Any]:
        """Get query patterns for backward compatibility"""
        return self.semantic_mappings.get('query_patterns', {})
    
    @property
    def system_capabilities(self) -> Dict[str, Any]:
        """Get system capabilities information"""
        return self.schema_structure.get('system_capabilities', {})
    
    @property
    def user_interaction_mappings(self) -> Dict[str, Any]:
        """Get user interaction mappings"""
        return self.semantic_mappings.get('user_interaction_mappings', {})


# Global unified model instance
unified_semantic_model = UnifiedSemanticModel()