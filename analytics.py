"""
Patient Journey Analytics - Core Analytics Module
Calculates drop-off percentages, time analysis, and bottleneck identification
"""

import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional
import xlsxwriter

class PatientJourneyAnalytics:
    """
    Main analytics class for patient journey analysis
    """
    
    def __init__(self, db_path: str = "patient_journey.db"):
        """
        Initialize analytics with database connection
        
        Args:
            db_path (str): Path to SQLite database file
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        
    def __del__(self):
        """Close database connection when object is destroyed"""
        if hasattr(self, 'conn'):
            self.conn.close()
    
    def load_data(self) -> Dict[str, pd.DataFrame]:
        """
        Load all patient journey data from database
        
        Returns:
            Dict[str, pd.DataFrame]: Dictionary containing all tables as DataFrames
        """
        tables = ['admissions', 'diagnoses', 'prescriptions', 'followups']
        data = {}
        
        for table in tables:
            query = f"SELECT * FROM {table}"
            data[table] = pd.read_sql_query(query, self.conn)
            
            # Convert date columns to datetime
            date_columns = [col for col in data[table].columns if 'date' in col.lower()]
            for col in date_columns:
                data[table][col] = pd.to_datetime(data[table][col])
        
        return data
    
    def calculate_drop_off_percentages(self, data: Dict[str, pd.DataFrame]) -> Dict[str, float]:
        """
        Calculate drop-off percentages between each stage
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            
        Returns:
            Dict[str, float]: Drop-off percentages for each transition
        """
        # Get counts at each stage
        total_admissions = len(data['admissions'])
        total_diagnoses = len(data['diagnoses'])
        total_prescriptions = len(data['prescriptions'])
        total_followups = len(data['followups'])
        
        # Calculate drop-off percentages
        drop_offs = {
            'admission_to_diagnosis': ((total_admissions - total_diagnoses) / total_admissions) * 100,
            'diagnosis_to_prescription': ((total_diagnoses - total_prescriptions) / total_diagnoses) * 100,
            'prescription_to_followup': ((total_prescriptions - total_followups) / total_prescriptions) * 100
        }
        
        return drop_offs
    
    def calculate_stage_retention(self, data: Dict[str, pd.DataFrame]) -> Dict[str, float]:
        """
        Calculate retention percentages at each stage
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            
        Returns:
            Dict[str, float]: Retention percentages for each stage
        """
        total_admissions = len(data['admissions'])
        total_diagnoses = len(data['diagnoses'])
        total_prescriptions = len(data['prescriptions'])
        total_followups = len(data['followups'])
        
        retention = {
            'admissions': 100.0,  # Base stage
            'diagnoses': (total_diagnoses / total_admissions) * 100,
            'prescriptions': (total_prescriptions / total_admissions) * 100,
            'followups': (total_followups / total_admissions) * 100
        }
        
        return retention
    
    def calculate_time_between_stages(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, float]]:
        """
        Calculate average time taken between each stage
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            
        Returns:
            Dict[str, Dict[str, float]]: Time statistics for each transition
        """
        time_stats = {}
        
        # Admission to Diagnosis
        if not data['diagnoses'].empty:
            merged_adm_diag = pd.merge(
                data['admissions'], 
                data['diagnoses'], 
                on='admission_id', 
                how='inner'
            )
            if not merged_adm_diag.empty:
                time_diff = (merged_adm_diag['diagnosis_date'] - merged_adm_diag['admission_date']).dt.days
                time_stats['admission_to_diagnosis'] = {
                    'mean_days': time_diff.mean(),
                    'median_days': time_diff.median(),
                    'std_days': time_diff.std(),
                    'min_days': time_diff.min(),
                    'max_days': time_diff.max()
                }
        
        # Diagnosis to Prescription
        if not data['prescriptions'].empty:
            merged_diag_pres = pd.merge(
                data['diagnoses'], 
                data['prescriptions'], 
                on='diagnosis_id', 
                how='inner'
            )
            if not merged_diag_pres.empty:
                time_diff = (merged_diag_pres['prescription_date'] - merged_diag_pres['diagnosis_date']).dt.days
                time_stats['diagnosis_to_prescription'] = {
                    'mean_days': time_diff.mean(),
                    'median_days': time_diff.median(),
                    'std_days': time_diff.std(),
                    'min_days': time_diff.min(),
                    'max_days': time_diff.max()
                }
        
        # Prescription to Follow-up
        if not data['followups'].empty:
            merged_pres_follow = pd.merge(
                data['prescriptions'], 
                data['followups'], 
                on='prescription_id', 
                how='inner'
            )
            if not merged_pres_follow.empty:
                time_diff = (merged_pres_follow['followup_date'] - merged_pres_follow['prescription_date']).dt.days
                time_stats['prescription_to_followup'] = {
                    'mean_days': time_diff.mean(),
                    'median_days': time_diff.median(),
                    'std_days': time_diff.std(),
                    'min_days': time_diff.min(),
                    'max_days': time_diff.max()
                }
        
        return time_stats
    
    def identify_bottlenecks(self, drop_offs: Dict[str, float]) -> Tuple[str, float]:
        """
        Identify the stage with the highest drop-off rate
        
        Args:
            drop_offs (Dict[str, float]): Drop-off percentages
            
        Returns:
            Tuple[str, float]: Stage with highest drop-off and its percentage
        """
        max_drop_off = max(drop_offs.items(), key=lambda x: x[1])
        return max_drop_off
    
    def get_stage_counts(self, data: Dict[str, pd.DataFrame]) -> Dict[str, int]:
        """
        Get patient counts at each stage
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            
        Returns:
            Dict[str, int]: Patient counts at each stage
        """
        return {
            'admissions': len(data['admissions']),
            'diagnoses': len(data['diagnoses']),
            'prescriptions': len(data['prescriptions']),
            'followups': len(data['followups'])
        }
    
    def generate_summary_report(self, data: Dict[str, pd.DataFrame]) -> str:
        """
        Generate a comprehensive summary report
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            
        Returns:
            str: Formatted summary report
        """
        # Calculate all metrics
        drop_offs = self.calculate_drop_off_percentages(data)
        retention = self.calculate_stage_retention(data)
        time_stats = self.calculate_time_between_stages(data)
        stage_counts = self.get_stage_counts(data)
        bottleneck_stage, bottleneck_percentage = self.identify_bottlenecks(drop_offs)
        
        report = f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                           PATIENT JOURNEY ANALYTICS REPORT                  ║
╚══════════════════════════════════════════════════════════════════════════════╝

📊 STAGE COUNTS:
   • Total Admissions: {stage_counts['admissions']:,}
   • Total Diagnoses: {stage_counts['diagnoses']:,}
   • Total Prescriptions: {stage_counts['prescriptions']:,}
   • Total Follow-ups: {stage_counts['followups']:,}

📈 RETENTION RATES:
   • Admissions → Diagnoses: {retention['diagnoses']:.1f}%
   • Admissions → Prescriptions: {retention['prescriptions']:.1f}%
   • Admissions → Follow-ups: {retention['followups']:.1f}%

📉 DROP-OFF PERCENTAGES:
   • Admission → Diagnosis: {drop_offs['admission_to_diagnosis']:.1f}%
   • Diagnosis → Prescription: {drop_offs['diagnosis_to_prescription']:.1f}%
   • Prescription → Follow-up: {drop_offs['prescription_to_followup']:.1f}%

⏱️  AVERAGE TIME BETWEEN STAGES:
"""
        
        for stage, stats in time_stats.items():
            stage_name = stage.replace('_', ' → ').title()
            report += f"   • {stage_name}: {stats['mean_days']:.1f} days (median: {stats['median_days']:.1f} days)\n"
        
        report += f"""
🚨 BOTTLENECK IDENTIFICATION:
   • Highest Drop-off Stage: {bottleneck_stage.replace('_', ' → ').title()}
   • Drop-off Percentage: {bottleneck_percentage:.1f}%

💡 INSIGHTS:
   • Overall completion rate: {retention['followups']:.1f}% of patients complete the full journey
   • {stage_counts['admissions'] - stage_counts['diagnoses']:,} patients ({drop_offs['admission_to_diagnosis']:.1f}%) drop off before diagnosis
   • {stage_counts['diagnoses'] - stage_counts['prescriptions']:,} patients ({drop_offs['diagnosis_to_prescription']:.1f}%) drop off before prescription
   • {stage_counts['prescriptions'] - stage_counts['followups']:,} patients ({drop_offs['prescription_to_followup']:.1f}%) drop off before follow-up
"""
        
        return report
    
    def create_funnel_chart(self, data: Dict[str, pd.DataFrame], save_path: str = "patient_journey_funnel.png"):
        """
        Create a funnel chart showing patient progression through stages
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            save_path (str): Path to save the chart
        """
        stage_counts = self.get_stage_counts(data)
        retention = self.calculate_stage_retention(data)
        
        # Prepare data for funnel chart
        stages = ['Admissions', 'Diagnoses', 'Prescriptions', 'Follow-ups']
        counts = [stage_counts['admissions'], stage_counts['diagnoses'], 
                 stage_counts['prescriptions'], stage_counts['followups']]
        percentages = [retention['admissions'], retention['diagnoses'], 
                      retention['prescriptions'], retention['followups']]
        
        # Create the funnel chart
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 8))
        
        # Funnel chart (bar chart style)
        colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']
        bars = ax1.barh(stages, counts, color=colors, alpha=0.8)
        
        # Add count labels on bars
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax1.text(bar.get_width() + max(counts) * 0.01, bar.get_y() + bar.get_height()/2, 
                    f'{count:,}', va='center', fontweight='bold')
        
        ax1.set_xlabel('Number of Patients', fontsize=12, fontweight='bold')
        ax1.set_title('Patient Journey Funnel - Counts', fontsize=14, fontweight='bold')
        ax1.grid(axis='x', alpha=0.3)
        
        # Retention percentage chart
        bars2 = ax2.barh(stages, percentages, color=colors, alpha=0.8)
        
        # Add percentage labels on bars
        for i, (bar, pct) in enumerate(zip(bars2, percentages)):
            ax2.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2, 
                    f'{pct:.1f}%', va='center', fontweight='bold')
        
        ax2.set_xlabel('Retention Percentage (%)', fontsize=12, fontweight='bold')
        ax2.set_title('Patient Journey Funnel - Retention Rates', fontsize=14, fontweight='bold')
        ax2.set_xlim(0, 105)
        ax2.grid(axis='x', alpha=0.3)
        
        # Add drop-off annotations
        drop_offs = self.calculate_drop_off_percentages(data)
        drop_off_labels = [
            f"Drop-off: {drop_offs['admission_to_diagnosis']:.1f}%",
            f"Drop-off: {drop_offs['diagnosis_to_prescription']:.1f}%",
            f"Drop-off: {drop_offs['prescription_to_followup']:.1f}%"
        ]
        
        for i, label in enumerate(drop_off_labels):
            ax1.text(max(counts) * 0.5, i + 0.5, label, ha='center', va='center', 
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="yellow", alpha=0.7),
                    fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"Funnel chart saved as: {save_path}")
    
    def export_to_excel(self, data: Dict[str, pd.DataFrame], save_path: str = "patient_journey_analysis_with_charts.xlsx"):
        """
        Export all analysis results to Excel with multiple sheets and formatting
        
        Args:
            data (Dict[str, pd.DataFrame]): Patient journey data
            save_path (str): Path to save the Excel file
        """
        print(f"📊 Exporting analysis results to Excel: {save_path}")
        
        # Calculate all metrics
        drop_offs = self.calculate_drop_off_percentages(data)
        retention = self.calculate_stage_retention(data)
        time_stats = self.calculate_time_between_stages(data)
        stage_counts = self.get_stage_counts(data)
        bottleneck_stage, bottleneck_percentage = self.identify_bottlenecks(drop_offs)
        
        # Create Excel writer with xlsxwriter engine
        with pd.ExcelWriter(save_path, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # Define formats
            header_format = workbook.add_format({
                'bold': True,
                'text_wrap': True,
                'valign': 'top',
                'fg_color': '#D7E4BC',
                'border': 1
            })
            
            number_format = workbook.add_format({'num_format': '0.0'})
            percentage_format = workbook.add_format({'num_format': '0.0%'})
            bold_format = workbook.add_format({'bold': True})
            
            # Sheet 1: Stage-wise Drop-off Percentages
            self._create_dropoff_sheet(writer, drop_offs, retention, stage_counts, header_format, percentage_format, bold_format)
            
            # Sheet 2: Time Analysis Between Stages
            self._create_time_analysis_sheet(writer, time_stats, header_format, number_format, bold_format)
            
            # Sheet 3: Bottleneck Summary
            self._create_bottleneck_sheet(writer, drop_offs, bottleneck_stage, bottleneck_percentage, 
                                        stage_counts, retention, header_format, percentage_format, bold_format)
            
            # Sheet 4: Funnel Chart Data
            self._create_funnel_data_sheet(writer, stage_counts, retention, drop_offs, header_format, percentage_format, bold_format)
            
            # Sheet 5: Charts and Visualizations
            self._create_charts_sheet(writer, stage_counts, retention, drop_offs, time_stats, header_format, percentage_format, bold_format)
            
            # Sheet 6: Raw Data Summary
            self._create_raw_data_sheet(writer, data, header_format, bold_format)
        
        print(f"✅ Excel file exported successfully: {save_path}")
    
    def _create_dropoff_sheet(self, writer, drop_offs, retention, stage_counts, header_format, percentage_format, bold_format):
        """Create drop-off analysis sheet"""
        # Prepare data for drop-off analysis
        stages = ['Admissions', 'Diagnoses', 'Prescriptions', 'Follow-ups']
        counts = [stage_counts['admissions'], stage_counts['diagnoses'], 
                 stage_counts['prescriptions'], stage_counts['followups']]
        retention_rates = [retention['admissions'], retention['diagnoses'], 
                          retention['prescriptions'], retention['followups']]
        
        # Create DataFrame
        dropoff_df = pd.DataFrame({
            'Stage': stages,
            'Patient Count': counts,
            'Retention Rate (%)': [rate for rate in retention_rates],
            'Cumulative Drop-off (%)': [100 - rate for rate in retention_rates]
        })
        
        # Add transition drop-offs
        transitions = ['Admission → Diagnosis', 'Diagnosis → Prescription', 'Prescription → Follow-up']
        transition_dropoffs = [drop_offs['admission_to_diagnosis'], 
                              drop_offs['diagnosis_to_prescription'], 
                              drop_offs['prescription_to_followup']]
        
        transition_df = pd.DataFrame({
            'Transition': transitions,
            'Drop-off Percentage (%)': transition_dropoffs,
            'Patients Lost': [
                stage_counts['admissions'] - stage_counts['diagnoses'],
                stage_counts['diagnoses'] - stage_counts['prescriptions'],
                stage_counts['prescriptions'] - stage_counts['followups']
            ]
        })
        
        # Write to Excel
        dropoff_df.to_excel(writer, sheet_name='Drop-off Analysis', index=False, startrow=1)
        transition_df.to_excel(writer, sheet_name='Drop-off Analysis', index=False, startrow=len(dropoff_df) + 4)
        
        worksheet = writer.sheets['Drop-off Analysis']
        
        # Format headers
        for col_num, value in enumerate(dropoff_df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            worksheet.write(len(dropoff_df) + 3, col_num, value, header_format)
        
        # Format data
        for row in range(1, len(dropoff_df) + 1):
            worksheet.write(row, 2, dropoff_df.iloc[row-1, 2] / 100, percentage_format)
            worksheet.write(row, 3, dropoff_df.iloc[row-1, 3] / 100, percentage_format)
        
        for row in range(len(dropoff_df) + 4, len(dropoff_df) + 4 + len(transition_df)):
            worksheet.write(row, 1, transition_df.iloc[row - len(dropoff_df) - 4, 1] / 100, percentage_format)
        
        # Auto-adjust column widths
        for i, col in enumerate(dropoff_df.columns):
            worksheet.set_column(i, i, max(len(str(col)), 15))
        
        # Add title
        worksheet.write(0, 0, 'STAGE-WISE DROP-OFF ANALYSIS', bold_format)
        worksheet.write(len(dropoff_df) + 2, 0, 'TRANSITION DROP-OFF ANALYSIS', bold_format)
    
    def _create_time_analysis_sheet(self, writer, time_stats, header_format, number_format, bold_format):
        """Create time analysis sheet"""
        if not time_stats:
            # Create empty sheet with message
            empty_df = pd.DataFrame({'Message': ['No time data available']})
            empty_df.to_excel(writer, sheet_name='Time Analysis', index=False)
            return
        
        # Prepare time analysis data
        time_data = []
        for stage, stats in time_stats.items():
            stage_name = stage.replace('_', ' → ').title()
            time_data.append({
                'Transition': stage_name,
                'Mean Days': stats['mean_days'],
                'Median Days': stats['median_days'],
                'Std Deviation': stats['std_days'],
                'Min Days': stats['min_days'],
                'Max Days': stats['max_days']
            })
        
        time_df = pd.DataFrame(time_data)
        time_df.to_excel(writer, sheet_name='Time Analysis', index=False, startrow=1)
        
        worksheet = writer.sheets['Time Analysis']
        
        # Format headers
        for col_num, value in enumerate(time_df.columns.values):
            worksheet.write(0, col_num, value, header_format)
        
        # Format numeric columns
        for row in range(1, len(time_df) + 1):
            for col in range(1, 6):  # Skip the first column (Transition)
                worksheet.write(row, col, time_df.iloc[row-1, col], number_format)
        
        # Auto-adjust column widths
        for i, col in enumerate(time_df.columns):
            worksheet.set_column(i, i, max(len(str(col)), 15))
        
        # Add title
        worksheet.write(0, 0, 'TIME ANALYSIS BETWEEN STAGES', bold_format)
    
    def _create_bottleneck_sheet(self, writer, drop_offs, bottleneck_stage, bottleneck_percentage, 
                               stage_counts, retention, header_format, percentage_format, bold_format):
        """Create bottleneck summary sheet"""
        # Prepare bottleneck analysis data
        bottleneck_data = {
            'Metric': [
                'Bottleneck Stage',
                'Bottleneck Drop-off %',
                'Overall Completion Rate %',
                'Total Patients Analyzed',
                'Patients Completing Full Journey',
                'Patients Lost in Bottleneck'
            ],
            'Value': [
                bottleneck_stage.replace('_', ' → ').title(),
                f"{bottleneck_percentage:.1f}%",
                f"{retention['followups']:.1f}%",
                f"{stage_counts['admissions']:,}",
                f"{stage_counts['followups']:,}",
                f"{stage_counts['prescriptions'] - stage_counts['followups']:,}"
            ]
        }
        
        bottleneck_df = pd.DataFrame(bottleneck_data)
        bottleneck_df.to_excel(writer, sheet_name='Bottleneck Summary', index=False, startrow=1)
        
        worksheet = writer.sheets['Bottleneck Summary']
        
        # Format headers
        for col_num, value in enumerate(bottleneck_df.columns.values):
            worksheet.write(0, col_num, value, header_format)
        
        # Auto-adjust column widths
        for i, col in enumerate(bottleneck_df.columns):
            worksheet.set_column(i, i, max(len(str(col)), 25))
        
        # Add title
        worksheet.write(0, 0, 'BOTTLENECK IDENTIFICATION SUMMARY', bold_format)
        
        # Add detailed drop-off breakdown
        start_row = len(bottleneck_df) + 3
        worksheet.write(start_row, 0, 'DETAILED DROP-OFF BREAKDOWN', bold_format)
        
        dropoff_breakdown = pd.DataFrame({
            'Transition': ['Admission → Diagnosis', 'Diagnosis → Prescription', 'Prescription → Follow-up'],
            'Drop-off %': [drop_offs['admission_to_diagnosis'], drop_offs['diagnosis_to_prescription'], drop_offs['prescription_to_followup']],
            'Patients Lost': [
                stage_counts['admissions'] - stage_counts['diagnoses'],
                stage_counts['diagnoses'] - stage_counts['prescriptions'],
                stage_counts['prescriptions'] - stage_counts['followups']
            ]
        })
        
        dropoff_breakdown.to_excel(writer, sheet_name='Bottleneck Summary', index=False, startrow=start_row + 1)
        
        # Format the breakdown table
        for col_num, value in enumerate(dropoff_breakdown.columns.values):
            worksheet.write(start_row, col_num, value, header_format)
        
        for row in range(start_row + 1, start_row + 1 + len(dropoff_breakdown)):
            worksheet.write(row, 1, dropoff_breakdown.iloc[row - start_row - 1, 1] / 100, percentage_format)
    
    def _create_funnel_data_sheet(self, writer, stage_counts, retention, drop_offs, header_format, percentage_format, bold_format):
        """Create funnel chart data sheet for Excel plotting"""
        # Prepare funnel data
        stages = ['Admissions', 'Diagnoses', 'Prescriptions', 'Follow-ups']
        counts = [stage_counts['admissions'], stage_counts['diagnoses'], 
                 stage_counts['prescriptions'], stage_counts['followups']]
        retention_rates = [retention['admissions'], retention['diagnoses'], 
                          retention['prescriptions'], retention['followups']]
        
        funnel_df = pd.DataFrame({
            'Stage': stages,
            'Patient Count': counts,
            'Retention Rate (%)': [rate for rate in retention_rates],
            'Drop-off Count': [
                stage_counts['admissions'] - stage_counts['diagnoses'],
                stage_counts['diagnoses'] - stage_counts['prescriptions'],
                stage_counts['prescriptions'] - stage_counts['followups'],
                0  # No drop-off after follow-up
            ],
            'Drop-off Rate (%)': [
                drop_offs['admission_to_diagnosis'],
                drop_offs['diagnosis_to_prescription'],
                drop_offs['prescription_to_followup'],
                0
            ]
        })
        
        funnel_df.to_excel(writer, sheet_name='Funnel Chart Data', index=False, startrow=1)
        
        worksheet = writer.sheets['Funnel Chart Data']
        
        # Format headers
        for col_num, value in enumerate(funnel_df.columns.values):
            worksheet.write(0, col_num, value, header_format)
        
        # Format data
        for row in range(1, len(funnel_df) + 1):
            worksheet.write(row, 2, funnel_df.iloc[row-1, 2] / 100, percentage_format)
            worksheet.write(row, 4, funnel_df.iloc[row-1, 4] / 100, percentage_format)
        
        # Auto-adjust column widths
        for i, col in enumerate(funnel_df.columns):
            worksheet.set_column(i, i, max(len(str(col)), 18))
        
        # Add title
        worksheet.write(0, 0, 'FUNNEL CHART DATA - READY FOR EXCEL CHARTING', bold_format)
        
        # Add instructions
        instructions = [
            "Instructions for creating funnel chart in Excel:",
            "1. Select the data range (Stage, Patient Count)",
            "2. Insert > Charts > Bar Chart > Clustered Bar",
            "3. Format as needed for funnel visualization",
            "4. Consider using a horizontal bar chart for better funnel appearance"
        ]
        
        start_instructions = len(funnel_df) + 3
        for i, instruction in enumerate(instructions):
            worksheet.write(start_instructions + i, 0, instruction)
    
    def _create_charts_sheet(self, writer, stage_counts, retention, drop_offs, time_stats, header_format, percentage_format, bold_format):
        """Create charts and visualizations sheet with embedded Excel charts"""
        # Create a new worksheet for charts
        workbook = writer.book
        worksheet = workbook.add_worksheet('Charts & Visualizations')
        
        # Set up data for charts
        stages = ['Admissions', 'Diagnoses', 'Prescriptions', 'Follow-ups']
        counts = [stage_counts['admissions'], stage_counts['diagnoses'], 
                 stage_counts['prescriptions'], stage_counts['followups']]
        retention_rates = [retention['admissions'], retention['diagnoses'], 
                          retention['prescriptions'], retention['followups']]
        
        # Write data to worksheet for charting
        worksheet.write(0, 0, 'Stage', header_format)
        worksheet.write(0, 1, 'Patient Count', header_format)
        worksheet.write(0, 2, 'Retention Rate (%)', header_format)
        
        for i, (stage, count, rate) in enumerate(zip(stages, counts, retention_rates)):
            worksheet.write(i + 1, 0, stage)
            worksheet.write(i + 1, 1, count)
            worksheet.write(i + 1, 2, rate / 100, percentage_format)
        
        # Create Funnel Chart (Bar Chart)
        funnel_chart = workbook.add_chart({'type': 'bar'})
        funnel_chart.add_series({
            'name': 'Patient Count',
            'categories': ['Charts & Visualizations', 1, 0, len(stages), 0],
            'values': ['Charts & Visualizations', 1, 1, len(stages), 1],
            'data_labels': {'value': True, 'position': 'outside_end'},
            'fill': {'color': '#2E86AB'}
        })
        
        funnel_chart.set_title({
            'name': 'Patient Journey Funnel - Patient Counts',
            'name_font': {'size': 14, 'bold': True}
        })
        funnel_chart.set_x_axis({
            'name': 'Stage',
            'name_font': {'size': 12, 'bold': True}
        })
        funnel_chart.set_y_axis({
            'name': 'Number of Patients',
            'name_font': {'size': 12, 'bold': True}
        })
        funnel_chart.set_style(10)
        funnel_chart.set_size({'width': 720, 'height': 480})
        
        # Insert funnel chart
        worksheet.insert_chart('E2', funnel_chart)
        
        # Create Retention Rate Chart (Line Chart)
        retention_chart = workbook.add_chart({'type': 'line'})
        retention_chart.add_series({
            'name': 'Retention Rate',
            'categories': ['Charts & Visualizations', 1, 0, len(stages), 0],
            'values': ['Charts & Visualizations', 1, 2, len(stages), 2],
            'data_labels': {'value': True, 'percentage': True},
            'line': {'color': '#A23B72', 'width': 3},
            'marker': {'type': 'circle', 'size': 8, 'fill': {'color': '#A23B72'}}
        })
        
        retention_chart.set_title({
            'name': 'Patient Journey Retention Rates',
            'name_font': {'size': 14, 'bold': True}
        })
        retention_chart.set_x_axis({
            'name': 'Stage',
            'name_font': {'size': 12, 'bold': True}
        })
        retention_chart.set_y_axis({
            'name': 'Retention Rate (%)',
            'name_font': {'size': 12, 'bold': True},
            'min': 0,
            'max': 1,
            'num_format': '0%'
        })
        retention_chart.set_style(10)
        retention_chart.set_size({'width': 720, 'height': 480})
        
        # Insert retention chart
        worksheet.insert_chart('E30', retention_chart)
        
        # Create Drop-off Analysis Chart (Column Chart)
        transitions = ['Admission →\nDiagnosis', 'Diagnosis →\nPrescription', 'Prescription →\nFollow-up']
        dropoff_values = [drop_offs['admission_to_diagnosis'], 
                         drop_offs['diagnosis_to_prescription'], 
                         drop_offs['prescription_to_followup']]
        
        # Write drop-off data
        worksheet.write(0, 4, 'Transition', header_format)
        worksheet.write(0, 5, 'Drop-off %', header_format)
        
        for i, (transition, dropoff) in enumerate(zip(transitions, dropoff_values)):
            worksheet.write(i + 1, 4, transition)
            worksheet.write(i + 1, 5, dropoff / 100, percentage_format)
        
        dropoff_chart = workbook.add_chart({'type': 'column'})
        dropoff_chart.add_series({
            'name': 'Drop-off Rate',
            'categories': ['Charts & Visualizations', 1, 4, len(transitions), 4],
            'values': ['Charts & Visualizations', 1, 5, len(transitions), 5],
            'data_labels': {'value': True, 'percentage': True},
            'fill': {'color': '#F18F01'}
        })
        
        dropoff_chart.set_title({
            'name': 'Drop-off Rates by Transition',
            'name_font': {'size': 14, 'bold': True}
        })
        dropoff_chart.set_x_axis({
            'name': 'Transition',
            'name_font': {'size': 12, 'bold': True}
        })
        dropoff_chart.set_y_axis({
            'name': 'Drop-off Rate (%)',
            'name_font': {'size': 12, 'bold': True},
            'num_format': '0%'
        })
        dropoff_chart.set_style(10)
        dropoff_chart.set_size({'width': 720, 'height': 480})
        
        # Insert drop-off chart
        worksheet.insert_chart('E58', dropoff_chart)
        
        # Create Time Analysis Chart (if time data exists)
        if time_stats:
            time_transitions = []
            time_means = []
            
            for stage, stats in time_stats.items():
                stage_name = stage.replace('_', ' → ').title()
                time_transitions.append(stage_name)
                time_means.append(stats['mean_days'])
            
            # Write time data
            worksheet.write(0, 7, 'Transition', header_format)
            worksheet.write(0, 8, 'Avg Days', header_format)
            
            for i, (transition, mean_days) in enumerate(zip(time_transitions, time_means)):
                worksheet.write(i + 1, 7, transition)
                worksheet.write(i + 1, 8, mean_days)
            
            time_chart = workbook.add_chart({'type': 'column'})
            time_chart.add_series({
                'name': 'Average Days',
                'categories': ['Charts & Visualizations', 1, 7, len(time_transitions), 7],
                'values': ['Charts & Visualizations', 1, 8, len(time_transitions), 8],
                'data_labels': {'value': True},
                'fill': {'color': '#C73E1D'}
            })
            
            time_chart.set_title({
                'name': 'Average Time Between Stages',
                'name_font': {'size': 14, 'bold': True}
            })
            time_chart.set_x_axis({
                'name': 'Transition',
                'name_font': {'size': 12, 'bold': True}
            })
            time_chart.set_y_axis({
                'name': 'Average Days',
                'name_font': {'size': 12, 'bold': True}
            })
            time_chart.set_style(10)
            time_chart.set_size({'width': 720, 'height': 480})
            
            # Insert time chart
            worksheet.insert_chart('E86', time_chart)
        
        # Add summary text
        worksheet.write(0, 10, 'CHART SUMMARY', bold_format)
        summary_text = [
            "📊 Funnel Chart: Shows patient progression through stages",
            "📈 Retention Chart: Displays cumulative retention rates",
            "📉 Drop-off Chart: Highlights where patients are lost",
            "⏱️ Time Chart: Shows average time between stages",
            "",
            "💡 Key Insights:",
            f"• Main bottleneck: {max(drop_offs.items(), key=lambda x: x[1])[0].replace('_', ' → ').title()}",
            f"• Overall completion rate: {retention['followups']:.1f}%",
            f"• Total patients analyzed: {stage_counts['admissions']:,}"
        ]
        
        for i, text in enumerate(summary_text):
            worksheet.write(i + 1, 10, text)
        
        # Auto-adjust column widths
        worksheet.set_column('A:A', 15)
        worksheet.set_column('B:B', 15)
        worksheet.set_column('C:C', 18)
        worksheet.set_column('D:D', 5)
        worksheet.set_column('E:E', 15)
        worksheet.set_column('F:F', 15)
        worksheet.set_column('G:G', 5)
        worksheet.set_column('H:H', 15)
        worksheet.set_column('I:I', 15)
        worksheet.set_column('J:J', 5)
        worksheet.set_column('K:K', 40)
    
    def _create_raw_data_sheet(self, writer, data, header_format, bold_format):
        """Create raw data summary sheet"""
        # Create summary of raw data
        raw_data_summary = []
        
        for table_name, df in data.items():
            raw_data_summary.append({
                'Table': table_name.title(),
                'Record Count': len(df),
                'Columns': ', '.join(df.columns.tolist()),
                'Date Range': self._get_date_range(df) if any('date' in col.lower() for col in df.columns) else 'N/A'
            })
        
        summary_df = pd.DataFrame(raw_data_summary)
        summary_df.to_excel(writer, sheet_name='Raw Data Summary', index=False, startrow=1)
        
        worksheet = writer.sheets['Raw Data Summary']
        
        # Format headers
        for col_num, value in enumerate(summary_df.columns.values):
            worksheet.write(0, col_num, value, header_format)
        
        # Auto-adjust column widths
        for i, col in enumerate(summary_df.columns):
            worksheet.set_column(i, i, max(len(str(col)), 20))
        
        # Add title
        worksheet.write(0, 0, 'RAW DATA SUMMARY', bold_format)
    
    def _get_date_range(self, df):
        """Get date range from DataFrame"""
        date_columns = [col for col in df.columns if 'date' in col.lower()]
        if not date_columns:
            return 'N/A'
        
        try:
            min_date = df[date_columns[0]].min()
            max_date = df[date_columns[0]].max()
            return f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
        except:
            return 'N/A'
    
    def run_complete_analysis(self) -> Dict:
        """
        Run complete patient journey analysis
        
        Returns:
            Dict: Complete analysis results
        """
        print("Loading patient journey data...")
        data = self.load_data()
        
        print("Calculating analytics metrics...")
        drop_offs = self.calculate_drop_off_percentages(data)
        retention = self.calculate_stage_retention(data)
        time_stats = self.calculate_time_between_stages(data)
        stage_counts = self.get_stage_counts(data)
        bottleneck_stage, bottleneck_percentage = self.identify_bottlenecks(drop_offs)
        
        # Generate and print report
        report = self.generate_summary_report(data)
        print(report)
        
        # Create funnel chart
        print("Generating funnel chart...")
        self.create_funnel_chart(data)
        
        # Export to Excel
        print("Exporting results to Excel...")
        self.export_to_excel(data)
        
        return {
            'data': data,
            'drop_offs': drop_offs,
            'retention': retention,
            'time_stats': time_stats,
            'stage_counts': stage_counts,
            'bottleneck': (bottleneck_stage, bottleneck_percentage),
            'report': report
        }

if __name__ == "__main__":
    # Run analysis
    analytics = PatientJourneyAnalytics()
    results = analytics.run_complete_analysis()
