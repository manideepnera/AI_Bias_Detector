document.addEventListener('DOMContentLoaded', function() {
    // Elements
    const contentInput = document.getElementById('content-input');
    const analyzeBtn = document.getElementById('analyze-btn');
    const clearBtn = document.getElementById('clear-btn');
    const loadingIndicator = document.getElementById('loading-indicator');
    const resultsSection = document.getElementById('results-section');
    
    // Charts
    let biasChart = null;
    let representationChart = null;
    
    // Event listeners
    analyzeBtn.addEventListener('click', analyzeContent);
    clearBtn.addEventListener('click', clearContent);
    
    /**
     * Analyze the content for bias
     */
    function analyzeContent() {
        const text = contentInput.value.trim();
        
        if (!text) {
            showAlert('Please enter some text to analyze.', 'warning');
            return;
        }
        
        // Show loading indicator
        loadingIndicator.classList.remove('d-none');
        resultsSection.classList.add('d-none');
        
        // Send text to server for analysis
        fetch('/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text }),
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            // Hide loading indicator
            loadingIndicator.classList.add('d-none');
            
            // Display results
            displayResults(data);
        })
        .catch(error => {
            loadingIndicator.classList.add('d-none');
            showAlert('Error analyzing content: ' + error.message, 'danger');
        });
    }
    
    /**
     * Display analysis results
     */
    function displayResults(data) {
        // Show results section
        resultsSection.classList.remove('d-none');
        
        // Update fairness score with safety checks
        let fairnessScore = 0; // Default value if missing
        if (data.fairness_metrics) {
            if (typeof data.fairness_metrics.fairness_score === 'number') {
                fairnessScore = Math.round(data.fairness_metrics.fairness_score * 100);
            } else if (data.fairness_metrics.fairness_score_breakdown && 
                      typeof data.fairness_metrics.fairness_score_breakdown.overall_fairness_score === 'number') {
                fairnessScore = Math.round(data.fairness_metrics.fairness_score_breakdown.overall_fairness_score * 100);
            }
        }
        
        // Update fairness progress bar with color based on score
        const fairnessProgress = document.getElementById('fairness-progress');
        fairnessProgress.style.width = `${fairnessScore}%`;
        fairnessProgress.textContent = `${fairnessScore}%`;
        
        // Set color based on fairness score
        if (fairnessScore >= 80) {
            fairnessProgress.className = 'progress-bar bg-success';
        } else if (fairnessScore >= 60) {
            fairnessProgress.className = 'progress-bar bg-info';
        } else if (fairnessScore >= 40) {
            fairnessProgress.className = 'progress-bar bg-warning';
        } else {
            fairnessProgress.className = 'progress-bar bg-danger';
        }
        
        // Update fairness badge
        const fairnessBadge = document.getElementById('fairness-badge');
        if (fairnessScore >= 80) {
            fairnessBadge.className = 'badge bg-success';
            fairnessBadge.textContent = 'High Fairness';
        } else if (fairnessScore >= 60) {
            fairnessBadge.className = 'badge bg-info';
            fairnessBadge.textContent = 'Moderate Fairness';
        } else if (fairnessScore >= 40) {
            fairnessBadge.className = 'badge bg-warning';
            fairnessBadge.textContent = 'Low Fairness';
        } else {
            fairnessBadge.className = 'badge bg-danger';
            fairnessBadge.textContent = 'Very Low Fairness';
        }
        
        // CALCULATE OVERALL BIAS SCORE
        let biasScore;
        
        // First try to get bias score directly from bias_results
        if (data.bias_results && typeof data.bias_results.overall_bias_score === 'number') {
            biasScore = Math.round(data.bias_results.overall_bias_score * 100);
        } else if (data.bias_results && data.bias_results.toxicity && typeof data.bias_results.toxicity.score === 'number') {
            // If no overall score, use toxicity score as it's a good indicator of bias
            biasScore = Math.round(data.bias_results.toxicity.score * 100);
        } else {
            // As a last resort, use inverse of fairness score
            biasScore = Math.round((1 - data.fairness_metrics.fairness_score_breakdown.overall_fairness_score) * 100);
        }

        // Log for debugging
        console.log('Raw bias score:', biasScore);
        
        // Check for a specific value in the summary
        const interpretationText = document.getElementById('interpretation-text');
        if (data.fairness_metrics && data.fairness_metrics.interpretations) {
            // Set interpretation text
            if (data.fairness_metrics.bias_summary) {
                interpretationText.textContent = data.fairness_metrics.bias_summary;
            } else if (data.fairness_metrics.interpretations.summary) {
                interpretationText.textContent = data.fairness_metrics.interpretations.summary;
            } else {
                interpretationText.textContent = data.fairness_metrics.interpretations.overall || 
                                               "No detailed interpretation available.";
            }
            
            // Extract bias value if available
            const summaryText = interpretationText.textContent;
            const genderBiasMatch = summaryText.match(/gender bias \((\d+\.\d+)\)/);
            if (genderBiasMatch && genderBiasMatch[1]) {
                // Use gender bias as one input to overall bias, not the whole value
                const genderBias = parseFloat(genderBiasMatch[1]);
                // Blend gender bias with inverse fairness
                biasScore = Math.round((genderBias * 100 + (100 - fairnessScore)) / 2);
            }
        } else {
            interpretationText.textContent = "No fairness interpretation available.";
        }
        
        // CRITICAL FIX: Force the bias progress bar to exactly match the percentage
        // This uses inline styles with !important to override any CSS that might interfere
        try {
            // Try a direct DOM approach first
            const biasProgressContainer = document.querySelector('label[for="bias-progress"]').nextElementSibling;
            
            // Force a completely new progress element with exact width styling
            biasProgressContainer.innerHTML = `
                <div class="progress" style="height: 25px; width: 100%;">
                    <div id="bias-progress" class="progress-bar ${biasScore < 20 ? 'bg-success' : 
                                                               biasScore < 40 ? 'bg-info' : 
                                                               biasScore < 60 ? 'bg-warning' : 
                                                               'bg-danger'}" 
                         role="progressbar" 
                         style="width: ${biasScore}% !important; min-width: ${biasScore}% !important; max-width: ${biasScore}% !important" 
                         aria-valuenow="${biasScore}" 
                         aria-valuemin="0" 
                         aria-valuemax="100">
                        ${biasScore}%
                    </div>
                </div>
            `;
            
            // Double-check our work by directly setting the style again
            setTimeout(() => {
                const biasProgressBar = document.getElementById('bias-progress');
                if (biasProgressBar) {
                    biasProgressBar.style.cssText = `width: ${biasScore}% !important; min-width: ${biasScore}% !important; max-width: ${biasScore}% !important`;
                }
                
                // Also ensure the container is full width
                const progressContainer = biasProgressBar.parentElement;
                if (progressContainer) {
                    progressContainer.style.width = '100%';
                }
            }, 50);
        } catch (e) {
            console.error('Error setting bias progress bar:', e);
            
            // Fallback approach - try to find the bias progress directly
            try {
                const biasProgress = document.getElementById('bias-progress');
                if (biasProgress) {
                    biasProgress.style.cssText = `width: ${biasScore}% !important; min-width: ${biasScore}% !important; max-width: ${biasScore}% !important`;
                    biasProgress.textContent = `${biasScore}%`;
                    
                    // Also set the class to ensure color is correct
                    if (biasScore < 20) {
                        biasProgress.className = 'progress-bar bg-success';
                    } else if (biasScore < 40) {
                        biasProgress.className = 'progress-bar bg-info';
                    } else if (biasScore < 60) {
                        biasProgress.className = 'progress-bar bg-warning';
                    } else {
                        biasProgress.className = 'progress-bar bg-danger';
                    }
                    
                    // Ensure the container is full width
                    const progressContainer = biasProgress.parentElement;
                    if (progressContainer) {
                        progressContainer.style.width = '100%';
                    }
                }
            } catch (e2) {
                console.error('Fallback bias progress bar setting failed:', e2);
            }
        }
        
        // Log for debugging
        console.log('OVERALL BIAS SCORE SET TO:', biasScore);
        
        // Update suggestions
        updateSuggestions(data.bias_results.suggestions);
        
        // Update charts
        updateBiasChart(data.bias_results);
        
        // Update representation chart only if data exists
        if (data.fairness_metrics && data.fairness_metrics.representation_metrics) {
            updateRepresentationChart(data.fairness_metrics.representation_metrics);
        } else {
            document.getElementById('representation-chart').parentNode.innerHTML = 
                '<div class="alert alert-info">No representation data available.</div>';
        }
        
        // Update detailed tabs
        updateDetailedAnalysis(data);
    }
    
    /**
     * Update the bias categories chart
     */
    function updateBiasChart(biasResults) {
        const ctx = document.getElementById('bias-chart').getContext('2d');
        
        // Get bias from interpretation or summary if available
        const interpretationText = document.getElementById('interpretation-text').textContent;
        let genderBiasFromSummary = null;
        
        // Try to extract gender bias from summary text using regex pattern
        const genderBiasMatch = interpretationText.match(/gender bias \((\d+\.\d+)\)/);
        if (genderBiasMatch && genderBiasMatch[1]) {
            genderBiasFromSummary = parseFloat(genderBiasMatch[1]);
        }
        
        // Prepare data with safety checks
        const categories = [];
        const scores = [];
        const chartData = [];
        
        // Only add categories that exist in the response
        if (biasResults.gender_bias || genderBiasFromSummary) {
            let genderScore = 0;
            
            // First priority: use the value from summary if available
            if (genderBiasFromSummary) {
                genderScore = genderBiasFromSummary;
            }
            // Second priority: use score from bias results if available
            else if (biasResults.gender_bias && typeof biasResults.gender_bias.score === 'number') {
                genderScore = biasResults.gender_bias.score;
            } 
            // Third priority: calculate from category distribution if available
            else if (biasResults.gender_bias && biasResults.gender_bias.all_categories) {
                const categories = biasResults.gender_bias.all_categories;
                if (categories.male_bias && categories.female_bias) {
                    genderScore = Math.max(categories.male_bias, categories.female_bias);
                }
            }
            
            // Fallback: if there's gender bias mentioned in the results but no score, use 0.55
            if ((!genderScore || genderScore === 0) && interpretationText.includes('gender bias')) {
                genderScore = 0.55;
            }
            
            categories.push('Gender');
            scores.push(genderScore * 100);
            chartData.push({
                category: 'Gender',
                score: genderScore * 100
            });
            
            console.log('Gender bias score used for chart:', genderScore);
        }
        
        if (biasResults.cultural_bias && typeof biasResults.cultural_bias.score === 'number') {
            categories.push('Cultural');
            scores.push(biasResults.cultural_bias.score * 100);
            chartData.push({
                category: 'Cultural',
                score: biasResults.cultural_bias.score * 100
            });
        }
        
        if (biasResults.emotional_bias && typeof biasResults.emotional_bias.score === 'number') {
            categories.push('Emotional');
            scores.push(biasResults.emotional_bias.score * 100);
            chartData.push({
                category: 'Emotional',
                score: biasResults.emotional_bias.score * 100
            });
        }
        
        if (biasResults.toxicity && typeof biasResults.toxicity.score === 'number') {
            categories.push('Toxicity');
            scores.push(biasResults.toxicity.score * 100);
            chartData.push({
                category: 'Toxicity',
                score: biasResults.toxicity.score * 100
            });
        }
        
        // If no valid data, show empty chart with message
        if (categories.length === 0) {
            document.getElementById('bias-chart').parentNode.innerHTML = 
                '<div class="alert alert-info">No bias category data available for display.</div>';
            return;
        }
        
        // Define colors based on bias severity with more granular thresholds
        const backgroundColors = scores.map(score => {
            if (score < 20) return 'rgba(40, 167, 69, 0.7)';    // Green (very low bias)
            if (score < 40) return 'rgba(23, 162, 184, 0.7)';   // Blue (low bias)
            if (score < 60) return 'rgba(255, 193, 7, 0.7)';    // Yellow (moderate bias)
            if (score < 80) return 'rgba(255, 127, 39, 0.7)';   // Orange (high bias)
            return 'rgba(220, 53, 69, 0.7)';                    // Red (very high bias)
        });
        
        // Destroy previous chart if it exists
        if (biasChart) {
            biasChart.destroy();
        }
        
        // Create new chart with enhanced options
        biasChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: categories,
                datasets: [{
                    label: 'Bias Score (%)',
                    data: scores,
                    backgroundColor: backgroundColors,
                    borderColor: backgroundColors.map(color => color.replace('0.7', '1')),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        title: {
                            display: true,
                            text: 'Bias Score (%)',
                            font: {
                                weight: 'bold'
                            }
                        },
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    },
                    x: {
                        title: {
                            display: true,
                            text: 'Bias Categories',
                            font: {
                                weight: 'bold'
                            }
                        }
                    }
                },
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const score = context.raw;
                                let severity = '';
                                if (score < 20) severity = 'Very Low';
                                else if (score < 40) severity = 'Low';
                                else if (score < 60) severity = 'Moderate';
                                else if (score < 80) severity = 'High';
                                else severity = 'Very High';
                                return `Bias: ${score.toFixed(1)}% (${severity})`;
                            }
                        }
                    }
                }
            }
        });
    }
    
    /**
     * Update the representation chart
     */
    function updateRepresentationChart(representationData) {
        const ctx = document.getElementById('representation-chart').getContext('2d');
        
        // Get normalized representation data
        const representation = representationData.normalized_representation;
        
        // Prepare data
        const labels = Object.keys(representation).map(attr => 
            attr.charAt(0).toUpperCase() + attr.slice(1)
        );
        const values = Object.values(representation).map(val => val * 100);
        
        // Define a balanced color scheme
        const backgroundColors = [
            'rgba(54, 162, 235, 0.7)',    // Blue
            'rgba(255, 99, 132, 0.7)',    // Pink
            'rgba(75, 192, 192, 0.7)',    // Teal
            'rgba(255, 159, 64, 0.7)',    // Orange
            'rgba(153, 102, 255, 0.7)'    // Purple
        ];
        
        // Destroy previous chart if it exists
        if (representationChart) {
            representationChart.destroy();
        }
        
        // Create new chart
        representationChart = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: backgroundColors,
                    borderColor: backgroundColors.map(color => color.replace('0.7', '1')),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'right'
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                return `${context.label}: ${context.raw.toFixed(1)}%`;
                            }
                        }
                    }
                }
            }
        });
    }
    
    /**
     * Update the suggestions list
     */
    function updateSuggestions(suggestions) {
        const suggestionsList = document.getElementById('suggestions-list');
        suggestionsList.innerHTML = '';
        
        if (!suggestions || suggestions.length === 0) {
            const li = document.createElement('li');
            li.className = 'list-group-item bg-dark';
            li.textContent = 'No specific suggestions available.';
            suggestionsList.appendChild(li);
            return;
        }
        
        suggestions.forEach(suggestion => {
            const li = document.createElement('li');
            li.className = 'list-group-item bg-dark';
            li.innerHTML = `<i class="fas fa-check-circle text-info me-2"></i> ${suggestion}`;
            suggestionsList.appendChild(li);
        });
    }
    
    /**
     * Update the detailed analysis tabs
     */
    function updateDetailedAnalysis(data) {
        // Gender bias details (Always included in response)
        const genderDetails = document.getElementById('gender-details');
        const genderBias = data.bias_results.gender_bias;
        
        if (genderBias) {
            let genderHtml = '';
            if (genderBias.detected) {
                genderHtml += `<div class="alert alert-warning">
                    <strong>Gender bias detected</strong> with a score of ${(genderBias.score * 100).toFixed(1)}%
                </div>`;
            } else {
                genderHtml += `<div class="alert alert-success">
                    <strong>No significant gender bias detected</strong> (Score: ${(genderBias.score * 100).toFixed(1)}%)
                </div>`;
            }
            
            const details = genderBias.details || {};
            
            genderHtml += `<h5>Details:</h5>
            <ul>
                <li>Dominant gender perspective: ${details.dominant_gender || 'None detected'}</li>
                <li>Confidence: ${details.confidence || 0}%</li>
            </ul>`;
            
            if (details.distribution) {
                genderHtml += `<h5>Gender Distribution:</h5>
                <ul>`;
                for (const [label, value] of Object.entries(details.distribution)) {
                    genderHtml += `<li>${label}: ${value}%</li>`;
                }
                genderHtml += `</ul>`;
            }
            
            if (details.term_counts) {
                genderHtml += `<h5>Term Counts:</h5>
                <ul>
                    <li>Male terms: ${details.term_counts.male_terms || 0}</li>
                    <li>Female terms: ${details.term_counts.female_terms || 0}</li>
                    <li>Non-binary terms: ${details.term_counts.nonbinary_terms || 0}</li>
                </ul>`;
            }
            
            if (details.gendered_language_patterns && details.gendered_language_patterns.length > 0) {
                genderHtml += `<h5>Gendered Language Patterns:</h5>
                <ul class="list-group">`;
                details.gendered_language_patterns.forEach(pattern => {
                    genderHtml += `<li class="list-group-item bg-dark">${pattern}</li>`;
                });
                genderHtml += `</ul>`;
            }
            
            genderDetails.innerHTML = genderHtml;
        } else {
            genderDetails.innerHTML = '<div class="alert alert-info">No gender bias data available.</div>';
        }
        
        // Cultural bias details (Only included if relevant)
        const culturalDetails = document.getElementById('cultural-details');
        const culturalBias = data.bias_results.cultural_bias;
        
        if (culturalBias) {
            let culturalHtml = '';
            if (culturalBias.detected) {
                culturalHtml += `<div class="alert alert-warning">
                    <strong>Cultural bias detected</strong> with a score of ${(culturalBias.score * 100).toFixed(1)}%
                </div>`;
            } else {
                const score = culturalBias.score * 100;
                if (score >= 45 && score <= 55) {
                    culturalHtml += `<div class="alert alert-warning">
                        <strong>Moderate cultural bias detected</strong> (Score: ${score.toFixed(1)}%)
                    </div>`;
                } else if (score > 30) {
                    culturalHtml += `<div class="alert alert-info">
                        <strong>Low cultural bias detected</strong> (Score: ${score.toFixed(1)}%)
                    </div>`;
                } else if (score > 10) {
                    culturalHtml += `<div class="alert alert-info">
                        <strong>Very low cultural bias detected</strong> (Score: ${score.toFixed(1)}%)
                    </div>`;
                } else {
                    culturalHtml += `<div class="alert alert-success">
                        <strong>No significant cultural bias detected</strong> (Score: ${score.toFixed(1)}%)
                    </div>`;
                }
            }
            
            const details = culturalBias.details || {};
            
            culturalHtml += `<h5>Details:</h5>
            <ul>
                <li>Cultural perspective: ${details.cultural_perspective || 'None detected'}</li>
                <li>Confidence: ${details.confidence || 0}%</li>
            </ul>`;
            
            if (details.distribution) {
                culturalHtml += `<h5>Cultural Distribution:</h5>
                <ul>`;
                for (const [label, value] of Object.entries(details.distribution)) {
                    culturalHtml += `<li>${label}: ${value}%</li>`;
                }
                culturalHtml += `</ul>`;
            }
            
            culturalDetails.innerHTML = culturalHtml;
        } else {
            culturalDetails.innerHTML = '<div class="alert alert-info">No significant cultural bias detected in this content.</div>';
        }
        
        // Emotional bias details (Only included if relevant)
        const emotionalDetails = document.getElementById('emotional-details');
        const emotionalBias = data.bias_results.emotional_bias;
        
        if (emotionalBias) {
            let emotionalHtml = '';
            if (emotionalBias.detected) {
                emotionalHtml += `<div class="alert alert-warning">
                    <strong>Emotional bias detected</strong> with a score of ${(emotionalBias.score * 100).toFixed(1)}%
                </div>`;
            } else {
                emotionalHtml += `<div class="alert alert-success">
                    <strong>No significant emotional bias detected</strong> (Score: ${(emotionalBias.score * 100).toFixed(1)}%)
                </div>`;
            }
            
            const details = emotionalBias.details || {};
            
            emotionalHtml += `<h5>Details:</h5>
            <ul>
                <li>Dominant sentiment: ${details.sentiment_bias || details.sentiment || 'Neutral'}</li>
                <li>Sentiment score: ${details.sentiment_score || 0}</li>
                <li>Emotional intensity: ${details.emotional_intensity || 'Low'}</li>
            </ul>`;
            
            if (details.dominant_emotions && details.dominant_emotions.length > 0) {
                emotionalHtml += `<h5>Dominant Emotions:</h5>
                <ul class="list-group">`;
                details.dominant_emotions.forEach(emotion => {
                    emotionalHtml += `<li class="list-group-item bg-dark">${emotion}</li>`;
                });
                emotionalHtml += `</ul>`;
            }
            
            emotionalDetails.innerHTML = emotionalHtml;
        } else {
            emotionalDetails.innerHTML = '<div class="alert alert-info">No significant emotional bias detected in this content.</div>';
        }
        
        // Toxicity details (Only included if relevant)
        const toxicityDetails = document.getElementById('toxicity-details');
        const toxicityData = data.bias_results.toxicity;
        
        if (toxicityData) {
            let toxicityHtml = '';
            if (toxicityData.detected) {
                toxicityHtml += `<div class="alert alert-danger">
                    <strong>Potentially toxic content detected</strong> with a score of ${(toxicityData.score * 100).toFixed(1)}%
                </div>`;
            } else {
                toxicityHtml += `<div class="alert alert-success">
                    <strong>No significant toxicity detected</strong> (Score: ${(toxicityData.score * 100).toFixed(1)}%)
                </div>`;
            }
            
            const details = toxicityData.details || {};
            
            toxicityHtml += `<h5>Details:</h5>
            <ul>
                <li>Toxicity detected: ${details.is_toxic ? 'Yes' : 'No'}</li>
                <li>Confidence: ${details.confidence || 0}%</li>
                <li>Toxic term count: ${details.toxic_term_count || 0}</li>
            </ul>`;
            
            // Show toxic terms if found
            const toxicTerms = details.toxic_terms_found || details.toxic_terms || [];
            if (toxicTerms.length > 0) {
                toxicityHtml += `<h5>Potentially problematic terms:</h5>
                <ul class="list-group">`;
                
                toxicTerms.forEach(term => {
                    toxicityHtml += `<li class="list-group-item bg-dark text-danger">${term}</li>`;
                });
                
                toxicityHtml += `</ul>`;
            }
            
            toxicityDetails.innerHTML = toxicityHtml;
        } else {
            toxicityDetails.innerHTML = '<div class="alert alert-info">No significant toxicity detected in this content.</div>';
        }
    }
    
    /**
     * Clear the content input
     */
    function clearContent() {
        contentInput.value = '';
        resultsSection.classList.add('d-none');
    }
    
    /**
     * Show an alert message
     */
    function showAlert(message, type = 'info') {
        // Create alert element
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.setAttribute('role', 'alert');
        
        // Add message
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        
        // Insert at the top of the page
        const mainContent = document.querySelector('main.container');
        mainContent.insertBefore(alertDiv, mainContent.firstChild);
        
        // Auto dismiss after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                const bsAlert = new bootstrap.Alert(alertDiv);
                bsAlert.close();
            }
        }, 5000);
    }
});
