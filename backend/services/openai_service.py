import os
from openai import OpenAI
from dotenv import load_dotenv
import json

load_dotenv()

class OpenAIService:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def analyze_data_for_segregation(self, sample_data: dict, user_conditions: str = None):
        """
        Use OpenAI to analyze data and suggest or apply segregation logic

        Args:
            sample_data: Sample rows from the consolidated data
            user_conditions: Optional user-provided segregation conditions

        Returns:
            Segregation rules or suggestions
        """
        prompt = f"""
        I have consolidated data from multiple Excel files. Here's a sample of the data:

        {json.dumps(sample_data, indent=2)}

        """

        if user_conditions:
            prompt += f"""
            The user wants to segregate the data based on these conditions:
            {user_conditions}

            Please analyze the data and provide:
            1. A JSON structure showing how to segregate the data into different columns/sheets
            2. Any data validation or cleaning suggestions
            3. Column mapping recommendations

            Return the response in valid JSON format.
            """
        else:
            prompt += """
            Please analyze this data and suggest intelligent ways to segregate it into meaningful categories.
            Consider patterns, data types, and logical groupings.

            Return suggestions in valid JSON format with:
            1. Suggested segregation rules
            2. Column groupings
            3. Any data quality issues noticed
            """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a data analysis expert specializing in Excel data processing and segregation."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            return json.loads(response.choices[0].message.content)
        except Exception as e:
            return {"error": f"OpenAI API error: {str(e)}"}

    def generate_column_mapping(self, columns_list: list):
        """
        Use OpenAI to suggest intelligent column mapping and standardization

        Args:
            columns_list: List of column names from different files

        Returns:
            Suggested column mapping
        """
        prompt = f"""
        I have multiple Excel files with these column names:

        {json.dumps(columns_list, indent=2)}

        Please suggest a standardized column mapping that:
        1. Identifies similar columns across files (e.g., "Name", "Full Name", "Customer Name")
        2. Suggests a unified column name for each group
        3. Identifies any columns that should be kept separate

        Return the response as valid JSON with the mapping structure.
        """

        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a data standardization expert."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )

            return json.loads(response.choices[0].message.content)
        except Exception as e:
            return {"error": f"OpenAI API error: {str(e)}"}
