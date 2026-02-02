"""
Shared Data Analysis Utilities
Centralized data analysis functions used across multiple agents
"""
from typing import Dict, Any, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class DataAnalyzer:
    """Centralized data analysis utilities"""
    
    @staticmethod
    def analyze_site_performance(data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze site performance patterns with concrete metrics"""
        
        if not data:
            return {"insights": [], "metrics": {}}
        
        site_metrics = {}
        total_count = 0
        
        for row in data:
            site = row.get('SITE_NAME', 'Unknown')
            count = row.get('DEVIATION_COUNT', 1)
            total_count += count
            
            if site not in site_metrics:
                site_metrics[site] = {
                    'count': 0,
                    'effectiveness_scores': [],
                    'risk_scores': []
                }
            
            site_metrics[site]['count'] += count
            
            # Collect effectiveness scores
            effectiveness = row.get('CAPA_EFFECTIVENESS_SCORE') or row.get('AVG_CAPA_EFFECTIVENESS')
            if effectiveness is not None:
                site_metrics[site]['effectiveness_scores'].append(float(effectiveness))
            
            # Collect risk scores  
            risk_score = row.get('FINAL_RISK_SCORE')
            if risk_score is not None:
                site_metrics[site]['risk_scores'].append(float(risk_score))
        
        insights = []
        metrics = {}
        
        if len(site_metrics) > 1:
            # Find best and worst performing sites
            site_counts = [(site, metrics['count']) for site, metrics in site_metrics.items()]
            site_counts.sort(key=lambda x: x[1], reverse=True)
            
            highest_site = site_counts[0]
            lowest_site = site_counts[-1]
            
            highest_pct = (highest_site[1] / total_count) * 100 if total_count > 0 else 0
            lowest_pct = (lowest_site[1] / total_count) * 100 if total_count > 0 else 0
            
            insights.append(f"{highest_site[0]} leads with {highest_site[1]} cases ({highest_pct:.1f}%), {lowest_site[0]} has {lowest_site[1]} cases ({lowest_pct:.1f}%)")
            
            metrics['highest_site'] = highest_site
            metrics['lowest_site'] = lowest_site
            metrics['total_sites'] = len(site_metrics)
            
            # Calculate effectiveness by site if available
            site_effectiveness = {}
            for site, site_data in site_metrics.items():
                if site_data['effectiveness_scores']:
                    avg_eff = sum(site_data['effectiveness_scores']) / len(site_data['effectiveness_scores'])
                    site_effectiveness[site] = avg_eff
            
            if site_effectiveness:
                best_eff_site = max(site_effectiveness.items(), key=lambda x: x[1])
                worst_eff_site = min(site_effectiveness.items(), key=lambda x: x[1])
                
                insights.append(f"{best_eff_site[0]} best effectiveness at {best_eff_site[1]:.3f} ({best_eff_site[1]*100:.1f}%), {worst_eff_site[0]} worst at {worst_eff_site[1]:.3f} ({worst_eff_site[1]*100:.1f}%)")
                
                metrics['best_effectiveness'] = best_eff_site
                metrics['worst_effectiveness'] = worst_eff_site
        
        return {"insights": insights, "metrics": metrics}
    
    @staticmethod
    def analyze_risk_distribution(data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze risk classification patterns with concrete metrics"""
        
        if not data:
            return {"insights": [], "metrics": {}}
        
        risk_counts = {}
        total_count = 0
        
        for row in data:
            risk = row.get('FINAL_RISK_CLASSIFICATION', 'Unknown')
            count = row.get('DEVIATION_COUNT', 1)
            risk_counts[risk] = risk_counts.get(risk, 0) + count
            total_count += count
        
        insights = []
        metrics = {}
        
        if risk_counts and len(risk_counts) > 1:
            # Calculate concrete percentages for each risk level
            risk_details = []
            for risk, count in sorted(risk_counts.items(), key=lambda x: x[1], reverse=True):
                pct = (count / total_count) * 100 if total_count > 0 else 0
                risk_details.append(f"{risk}: {count} cases ({pct:.1f}%)")
            
            insights.append(f"Risk distribution: {', '.join(risk_details)}")
            
            # Add specific alerts for critical cases
            critical_count = risk_counts.get('Critical', 0)
            if critical_count > 0:
                critical_pct = (critical_count / total_count) * 100
                insights.append(f"{critical_count} critical cases ({critical_pct:.1f}%) require immediate attention")
                metrics['critical_alert'] = True
                metrics['critical_count'] = critical_count
                metrics['critical_percentage'] = critical_pct
            
            metrics['risk_distribution'] = risk_counts
            metrics['total_count'] = total_count
        
        return {"insights": insights, "metrics": metrics}
    
    @staticmethod
    def analyze_capa_effectiveness(data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze CAPA effectiveness patterns with concrete metrics"""
        
        if not data:
            return {"insights": [], "metrics": {}}
        
        # Get effectiveness scores
        effectiveness_scores = []
        for row in data:
            score = row.get('CAPA_EFFECTIVENESS_SCORE') or row.get('AVG_CAPA_EFFECTIVENESS')
            if score is not None:
                effectiveness_scores.append(float(score))
        
        insights = []
        metrics = {}
        
        if effectiveness_scores:
            avg_effectiveness = sum(effectiveness_scores) / len(effectiveness_scores)
            max_effectiveness = max(effectiveness_scores)
            min_effectiveness = min(effectiveness_scores)
            high_effectiveness = sum(1 for score in effectiveness_scores if score >= 0.8)
            low_effectiveness = sum(1 for score in effectiveness_scores if score < 0.6)
            
            insights.append(f"Average effectiveness {avg_effectiveness:.3f} ({avg_effectiveness*100:.1f}%), Range {min_effectiveness:.3f}-{max_effectiveness:.3f}")
            insights.append(f"High (≥80%): {high_effectiveness}/{len(effectiveness_scores)} cases ({(high_effectiveness/len(effectiveness_scores)*100):.1f}%), Low (<60%): {low_effectiveness}/{len(effectiveness_scores)} cases ({(low_effectiveness/len(effectiveness_scores)*100):.1f}%)")
            
            if low_effectiveness > 0:
                low_pct = (low_effectiveness / len(effectiveness_scores)) * 100
                insights.append(f"{low_effectiveness} cases ({low_pct:.1f}%) show low effectiveness requiring immediate attention")
            
            # Add performance categorization
            if avg_effectiveness >= 0.8:
                insights.append("Excellent overall performance - average effectiveness above 80%")
            elif avg_effectiveness >= 0.6:
                insights.append(f"Moderate performance - average effectiveness {avg_effectiveness*100:.1f}% needs improvement")
            else:
                insights.append(f"Poor performance - average effectiveness {avg_effectiveness*100:.1f}% requires urgent intervention")
            
            metrics.update({
                'avg_effectiveness': avg_effectiveness,
                'max_effectiveness': max_effectiveness,
                'min_effectiveness': min_effectiveness,
                'high_count': high_effectiveness,
                'low_count': low_effectiveness,
                'total_scores': len(effectiveness_scores)
            })
        
        return {"insights": insights, "metrics": metrics}
    
    @staticmethod
    def analyze_root_cause_patterns(data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze root cause distribution patterns"""
        
        if not data:
            return {"insights": [], "metrics": {}}
        
        # Find root cause column
        root_cause_col = None
        sample_row = data[0] if data else {}
        for col in sample_row.keys():
            if 'root_cause' in col.lower() or 'cause_category' in col.lower():
                root_cause_col = col
                break
        
        insights = []
        metrics = {}
        
        if root_cause_col:
            # Count by root cause
            cause_counts = {}
            total_count = 0
            
            for row in data:
                cause = row.get(root_cause_col, 'Unknown')
                cause_counts[cause] = cause_counts.get(cause, 0) + 1
                total_count += 1
            
            if cause_counts:
                # Find dominant cause
                dominant_cause = max(cause_counts.items(), key=lambda x: x[1])
                dominant_pct = (dominant_cause[1] / total_count) * 100
                
                insights.append(f"{dominant_cause[0]} is the dominant root cause with {dominant_cause[1]} cases ({dominant_pct:.1f}%)")
                
                # List all causes with counts
                cause_breakdown = [f"{cause}: {count} cases" for cause, count in sorted(cause_counts.items(), key=lambda x: x[1], reverse=True)]
                insights.append(f"Root cause breakdown: {', '.join(cause_breakdown)}")
                
                metrics.update({
                    'dominant_cause': dominant_cause,
                    'cause_distribution': cause_counts,
                    'total_count': total_count
                })
        
        return {"insights": insights, "metrics": metrics}
    
    @staticmethod
    def detect_filtered_query(user_query: str, data: List[Dict[str, Any]]) -> bool:
        """Check if this is a filtered analysis query"""
        
        if not data:
            return False
        
        query_lower = user_query.lower()
        
        # Check for specific filter keywords
        filter_keywords = [
            "equipment", "human", "environmental", "process gap",
            "critical", "major", "minor",
            "open", "closed", "in_progress",
            "only", "specific", "particular", "caused by"
        ]
        
        has_filter_keywords = any(keyword in query_lower for keyword in filter_keywords)
        
        # Check if data shows signs of being filtered
        root_causes = set(row.get('ROOT_CAUSE_CATEGORY') for row in data if row.get('ROOT_CAUSE_CATEGORY'))
        risk_levels = set(row.get('FINAL_RISK_CLASSIFICATION') for row in data if row.get('FINAL_RISK_CLASSIFICATION'))
        statuses = set(row.get('DEVIATION_STATUS') for row in data if row.get('DEVIATION_STATUS'))
        
        # If any dimension has only 1 unique value and we have filter keywords, it's likely filtered
        single_value_dimensions = []
        if len(root_causes) == 1:
            single_value_dimensions.append("root_cause")
        if len(risk_levels) == 1:
            single_value_dimensions.append("risk")
        if len(statuses) == 1:
            single_value_dimensions.append("status")
        
        return has_filter_keywords and len(single_value_dimensions) > 0
    
    @staticmethod
    def calculate_key_metrics(data: List[Dict[str, Any]], is_capa_focused: bool = False) -> Dict[str, Any]:
        """Calculate key performance metrics from data"""
        
        if not data:
            return {}
        
        metrics = {}
        
        # Overall totals
        total_deviations = sum(row.get('TOTAL_DEVIATIONS', 0) for row in data if row.get('TOTAL_DEVIATIONS') is not None)
        if total_deviations > 0:
            metrics['total_deviations'] = total_deviations
        
        # Average effectiveness
        effectiveness_values = [row.get('AVG_CAPA_EFFECTIVENESS') for row in data if row.get('AVG_CAPA_EFFECTIVENESS') is not None]
        if effectiveness_values:
            avg_effectiveness = sum(effectiveness_values) / len(effectiveness_values)
            metrics['avg_effectiveness'] = avg_effectiveness
        
        # Effectiveness percentage average
        eff_percentages = [row.get('EFFECTIVENESS_PERCENTAGE') for row in data if row.get('EFFECTIVENESS_PERCENTAGE') is not None]
        if eff_percentages:
            avg_eff_pct = sum(eff_percentages) / len(eff_percentages)
            metrics['avg_effectiveness_percentage'] = avg_eff_pct
        
        # Effective vs Ineffective CAPA totals
        total_effective = sum(row.get('EFFECTIVE_CAPA_COUNT', 0) for row in data if row.get('EFFECTIVE_CAPA_COUNT') is not None)
        total_ineffective = sum(row.get('INEFFECTIVE_CAPA_COUNT', 0) for row in data if row.get('INEFFECTIVE_CAPA_COUNT') is not None)
        
        if total_effective > 0 or total_ineffective > 0:
            total_capas = total_effective + total_ineffective
            if total_capas > 0:
                success_rate = (total_effective / total_capas) * 100
                metrics.update({
                    'total_effective': total_effective,
                    'total_ineffective': total_ineffective,
                    'total_capas': total_capas,
                    'success_rate': success_rate
                })
        
        return metrics