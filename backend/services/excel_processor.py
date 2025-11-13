import pandas as pd
from typing import List, Dict
import os
from datetime import datetime


class ExcelProcessor:
    def __init__(self):
        self.consolidated_data = None
        self.file_metadata = []

    def read_excel_files(self, file_paths: List[str]) -> pd.DataFrame:
        """
        Read multiple Excel files and consolidate them

        Args:
            file_paths: List of paths to Excel files

        Returns:
            Consolidated DataFrame
        """
        all_data = []

        for file_path in file_paths:
            try:
                # Read Excel file
                df = pd.read_excel(file_path, engine='openpyxl')

                # Add source file column
                df['_source_file'] = os.path.basename(file_path)

                # Store metadata
                self.file_metadata.append({
                    'filename': os.path.basename(file_path),
                    'rows': len(df),
                    'columns': list(df.columns)
                })

                all_data.append(df)
            except Exception as e:
                raise Exception(f"Error reading {file_path}: {str(e)}")

        # Concatenate all DataFrames
        if all_data:
            self.consolidated_data = pd.concat(all_data, ignore_index=True, sort=False)
            return self.consolidated_data
        else:
            raise Exception("No data to consolidate")

    def get_sample_data(self, num_rows: int = 5) -> dict:
        """
        Get sample data for OpenAI analysis

        Args:
            num_rows: Number of sample rows to return

        Returns:
            Dictionary with sample data
        """
        if self.consolidated_data is None:
            return {}

        sample = self.consolidated_data.head(num_rows)
        return {
            'columns': list(self.consolidated_data.columns),
            'sample_rows': sample.to_dict(orient='records'),
            'total_rows': len(self.consolidated_data),
            'data_types': self.consolidated_data.dtypes.astype(str).to_dict()
        }

    def apply_segregation_rules(self, rules: Dict) -> Dict[str, pd.DataFrame]:
        """
        Apply segregation rules to the consolidated data

        Args:
            rules: Dictionary containing segregation rules

        Returns:
            Dictionary of segregated DataFrames
        """
        if self.consolidated_data is None:
            raise Exception("No consolidated data available")

        segregated_data = {}

        # Example: Segregate by column conditions
        # This will be customized based on user-provided rules
        if 'conditions' in rules:
            for condition_name, condition in rules['conditions'].items():
                try:
                    # Apply condition filter
                    filtered_df = self.consolidated_data.query(condition['query'])
                    segregated_data[condition_name] = filtered_df
                except Exception as e:
                    print(f"Error applying condition {condition_name}: {str(e)}")

        return segregated_data

    def create_output_excel(self, output_path: str, segregated_data: Dict[str, pd.DataFrame] = None,
                           column_groups: Dict = None):
        """
        Create output Excel file with segregated data

        Args:
            output_path: Path where output file will be saved
            segregated_data: Dictionary of segregated DataFrames (optional)
            column_groups: Dictionary defining column groupings (optional)

        Returns:
            Path to the created file
        """
        if self.consolidated_data is None:
            raise Exception("No consolidated data available")

        # Create Excel writer
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            if segregated_data:
                # Write each segregated dataset to a different sheet
                for sheet_name, df in segregated_data.items():
                    # Clean sheet name (Excel has restrictions)
                    clean_name = sheet_name[:31].replace('/', '_').replace('\\', '_')
                    df.to_excel(writer, sheet_name=clean_name, index=False)
            elif column_groups:
                # Write data with columns grouped/reorganized
                for group_name, columns in column_groups.items():
                    clean_name = group_name[:31].replace('/', '_').replace('\\', '_')
                    available_cols = [col for col in columns if col in self.consolidated_data.columns]
                    if available_cols:
                        self.consolidated_data[available_cols].to_excel(
                            writer, sheet_name=clean_name, index=False
                        )
            else:
                # Write all consolidated data to a single sheet
                self.consolidated_data.to_excel(writer, sheet_name='Consolidated', index=False)

        return output_path

    def get_all_columns(self) -> List[str]:
        """Get all unique columns from consolidated data"""
        if self.consolidated_data is None:
            return []
        return list(self.consolidated_data.columns)

    def get_statistics(self) -> Dict:
        """Get statistics about the consolidated data"""
        if self.consolidated_data is None:
            return {}

        return {
            'total_rows': len(self.consolidated_data),
            'total_columns': len(self.consolidated_data.columns),
            'columns': list(self.consolidated_data.columns),
            'file_count': len(self.file_metadata),
            'files': self.file_metadata
        }
