// Offline Data Cache for Disease, Feeding, and Chatbot Data

// Disease Information Cache
const DISEASE_CACHE = {
    bacterial_infection: {
        id: 'bacterial_infection',
        name: 'Bacterial Infection',
        symptoms: ['Red spots on body', 'Fin erosion', 'Swollen abdomen', 'Pop-eye', 'Ulcers'],
        causes: ['Poor water quality', 'Overcrowding', 'Injured fish', 'Contaminated food'],
        treatment: 'Antibiotics (Oxytetracycline, Kanamycin), improve water quality, reduce stocking density, disinfect pond',
        prevention: 'Maintain good water quality, avoid overcrowding, use quality feed, quarantine new fish',
        severity: 'high'
    },
    fungal_infection: {
        id: 'fungal_infection',
        name: 'Fungal Infection (Saprolegniasis)',
        symptoms: ['Cotton-like growth on skin', 'White patches', 'Sluggish behavior', 'Loss of appetite'],
        causes: ['Injured fish', 'Poor water quality', 'Stress', 'Dead organic matter'],
        treatment: 'Salt bath (2-3%), Malachite green, Potassium permanganate, improve water quality',
        prevention: 'Remove dead fish, treat injuries promptly, maintain clean water',
        severity: 'medium'
    },
    parasitic_infection: {
        id: 'parasitic_infection',
        name: 'Parasitic Infection',
        symptoms: ['Fish rubbing against objects', 'White spots', 'Gasping at surface', 'Clamped fins'],
        causes: ['Contaminated water', 'Infected fish', 'Poor hygiene', 'Stress'],
        treatment: 'Formalin, Salt bath, Praziquantel, improve water quality',
        prevention: 'Quarantine new fish, regular pond cleaning, avoid overcrowding',
        severity: 'medium'
    },
    viral_infection: {
        id: 'viral_infection',
        name: 'Viral Infection',
        symptoms: ['Sudden death', 'Bleeding gills', 'Dark coloration', 'Swollen abdomen'],
        causes: ['Contaminated water', 'Infected stock', 'Poor biosecurity'],
        treatment: 'No specific cure, isolate affected fish, improve water quality, reduce stress',
        prevention: 'Strict biosecurity, quarantine, avoid introducing infected fish',
        severity: 'critical'
    },
    nutritional_deficiency: {
        id: 'nutritional_deficiency',
        name: 'Nutritional Deficiency',
        symptoms: ['Bent spine', 'Poor growth', 'Pale color', 'Weak fish'],
        causes: ['Poor quality feed', 'Imbalanced diet', 'Vitamin deficiency'],
        treatment: 'Provide balanced feed with vitamins, supplement diet',
        prevention: 'Use quality commercial feed, ensure balanced nutrition',
        severity: 'low'
    },
    healthy: {
        id: 'healthy',
        name: 'Healthy Fish',
        symptoms: ['Active swimming', 'Good appetite', 'Clear eyes', 'Normal coloration'],
        causes: ['Good water quality', 'Balanced diet', 'Proper care'],
        treatment: 'Continue current practices, monitor regularly',
        prevention: 'Maintain good water quality, balanced feeding, regular monitoring',
        severity: 'none'
    }
};

// Feeding Guidelines Cache
const FEEDING_GUIDELINES = {
    rohu: {
        id: 'rohu',
        name: 'Rohu',
        feeding_rate: '3-5% of body weight daily',
        frequency: '2-3 times per day',
        protein_requirement: '25-30%',
        notes: 'Omnivorous, prefers plant-based feed, feed during daylight hours'
    },
    catla: {
        id: 'catla',
        name: 'Catla',
        feeding_rate: '3-4% of body weight daily',
        frequency: '2 times per day',
        protein_requirement: '30-35%',
        notes: 'Surface feeder, prefers plankton, supplement with formulated feed'
    },
    mrigal: {
        id: 'mrigal',
        name: 'Mrigal',
        feeding_rate: '2-3% of body weight daily',
        frequency: '2 times per day',
        protein_requirement: '25-30%',
        notes: 'Bottom feeder, omnivorous, prefers detritus and plant matter'
    },
    common_carp: {
        id: 'common_carp',
        name: 'Common Carp',
        feeding_rate: '2-4% of body weight daily',
        frequency: '2-3 times per day',
        protein_requirement: '25-30%',
        notes: 'Omnivorous, hardy, accepts various feed types'
    },
    grass_carp: {
        id: 'grass_carp',
        name: 'Grass Carp',
        feeding_rate: '3-5% of body weight daily',
        frequency: '2-3 times per day',
        protein_requirement: '20-25%',
        notes: 'Herbivorous, requires aquatic plants, supplement with vegetable matter'
    },
    tilapia: {
        id: 'tilapia',
        name: 'Tilapia',
        feeding_rate: '3-5% of body weight daily',
        frequency: '3-4 times per day',
        protein_requirement: '28-32%',
        notes: 'Omnivorous, fast-growing, accepts various feeds'
    },
    pangasius: {
        id: 'pangasius',
        name: 'Pangasius',
        feeding_rate: '2-3% of body weight daily',
        frequency: '2 times per day',
        protein_requirement: '28-32%',
        notes: 'Carnivorous, requires high protein feed, bottom feeder'
    },
    trout: {
        id: 'trout',
        name: 'Trout',
        feeding_rate: '2-3% of body weight daily',
        frequency: '2-3 times per day',
        protein_requirement: '35-40%',
        notes: 'Carnivorous, requires cold water, high protein diet essential'
    }
};

// Water Quality Parameters
const WATER_QUALITY_PARAMS = {
    do: {
        name: 'Dissolved Oxygen',
        optimal: '5-8 mg/L',
        critical_low: '< 3 mg/L',
        critical_high: '> 12 mg/L',
        symptoms_low: 'Fish gasping at surface, reduced feeding, lethargy',
        symptoms_high: 'Gas bubble disease',
        treatment: 'Aeration, reduce stocking, remove organic matter'
    },
    ph: {
        name: 'pH Level',
        optimal: '6.5-8.5',
        critical_low: '< 6.0',
        critical_high: '> 9.0',
        symptoms_low: 'Fish stress, reduced growth',
        symptoms_high: 'Ammonia toxicity, fish mortality',
        treatment: 'Add lime (if low), add alum/vinegar (if high)'
    },
    temperature: {
        name: 'Water Temperature',
        optimal: '25-30°C',
        critical_low: '< 15°C',
        critical_high: '> 35°C',
        symptoms_low: 'Reduced metabolism, poor feeding',
        symptoms_high: 'Low oxygen, fish stress',
        treatment: 'Shade pond (if high), reduce depth (if cold)'
    },
    ammonia: {
        name: 'Ammonia',
        optimal: '< 0.05 mg/L',
        critical_low: 'N/A',
        critical_high: '> 0.5 mg/L',
        symptoms_low: 'N/A',
        symptoms_high: 'Fish mortality, gill damage',
        treatment: 'Stop feeding, increase aeration, water exchange'
    },
    nitrite: {
        name: 'Nitrite',
        optimal: '< 0.1 mg/L',
        critical_low: 'N/A',
        critical_high: '> 1.0 mg/L',
        symptoms_low: 'N/A',
        symptoms_high: 'Brown blood disease, fish mortality',
        treatment: 'Add salt (NaCl), increase aeration, water exchange'
    }
};

// Offline Chatbot Responses
const OFFLINE_CHATBOT_RESPONSES = {
    greeting: {
        keywords: ['hello', 'hi', 'hey', 'namaste', 'namaskar'],
        response: 'Hello! I am your fish farming assistant. How can I help you today? You can ask about fish diseases, feeding, water quality, or general farming tips.'
    },
    disease: {
        keywords: ['disease', 'sick', 'ill', 'problem', 'symptom', 'treatment'],
        response: 'For fish diseases, I can help identify common issues. Common symptoms include: red spots, white patches, fish rubbing against objects, or loss of appetite. Would you like me to help diagnose a specific problem?'
    },
    feeding: {
        keywords: ['feed', 'food', 'eating', 'diet', 'nutrition'],
        response: 'Proper feeding is crucial! Feed your fish 2-4% of their body weight daily, split into 2-3 meals. The exact amount depends on the fish type. What fish are you raising?'
    },
    water: {
        keywords: ['water', 'quality', 'oxygen', 'ph', 'temperature', 'ammonia'],
        response: 'Water quality is vital for fish health. Key parameters to monitor: Dissolved Oxygen (5-8 mg/L), pH (6.5-8.5), Temperature (25-30°C), Ammonia (< 0.05 mg/L). Do you need help with a specific water parameter?'
    },
    stocking: {
        keywords: ['stock', 'density', 'how many', 'crowd'],
        response: 'Stocking density depends on pond size and fish type. Generally: 3-5 fish per square meter for small ponds, 5-10 for larger ponds with aeration. Overcrowding leads to poor water quality and disease.'
    },
    harvest: {
        keywords: ['harvest', 'catch', 'sell', 'market'],
        response: 'Harvest timing depends on fish size and market demand. Most fish reach market size in 8-12 months. Best to harvest in early morning when water is cool. Need specific harvest advice?'
    },
    default: {
        keywords: [],
        response: 'I can help with fish diseases, feeding recommendations, water quality management, and general farming advice. Could you please be more specific about what you need help with?'
    }
};

// Initialize offline data cache
async function initializeOfflineData() {
    try {
        // Data is already available in memory via DISEASE_CACHE, FEEDING_GUIDELINES, etc.
        // No need to store in IndexedDB for now - data is small enough to keep in memory
        console.log('Offline data cache initialized - data available in memory');
    } catch (error) {
        console.error('Failed to initialize offline data:', error);
    }
}

// Get offline disease diagnosis
function getOfflineDiseaseDiagnosis(symptoms, fishType) {
    const symptomsLower = symptoms.map(s => s.toLowerCase());
    let bestMatch = null;
    let highestMatch = 0;

    for (const [key, disease] of Object.entries(DISEASE_CACHE)) {
        if (key === 'healthy') continue;
        
        const diseaseSymptoms = disease.symptoms.map(s => s.toLowerCase());
        let matchCount = 0;
        
        for (const symptom of symptomsLower) {
            for (const diseaseSymptom of diseaseSymptoms) {
                if (symptom.includes(diseaseSymptom) || diseaseSymptom.includes(symptom)) {
                    matchCount++;
                    break;
                }
            }
        }
        
        if (matchCount > highestMatch) {
            highestMatch = matchCount;
            bestMatch = disease;
        }
    }

    return bestMatch || DISEASE_CACHE.healthy;
}

// Get offline feeding recommendation
function getOfflineFeedingRecommendation(fishType, fishWeight, pondSize) {
    const fish = FEEDING_GUIDELINES[fishType.toLowerCase().replace(' ', '_')];
    if (!fish) {
        return {
            success: false,
            message: 'Fish type not found in offline database'
        };
    }

    const feedingRate = parseFloat(fish.feeding_rate.split('%')[0].split('-')[1] || fish.feeding_rate.split('%')[0]);
    const dailyFeed = (fishWeight * feedingRate / 100).toFixed(2);

    return {
        success: true,
        fish_type: fish.name,
        daily_feed_kg: dailyFeed,
        feeding_rate: fish.feeding_rate,
        frequency: fish.frequency,
        protein_requirement: fish.protein_requirement,
        notes: fish.notes
    };
}

// Get offline chatbot response
function getOfflineChatbotResponse(message) {
    const messageLower = message.toLowerCase();
    
    for (const [category, data] of Object.entries(OFFLINE_CHATBOT_RESPONSES)) {
        if (category === 'default') continue;
        
        for (const keyword of data.keywords) {
            if (messageLower.includes(keyword)) {
                return {
                    success: true,
                    response: data.response,
                    category: category,
                    offline: true
                };
            }
        }
    }

    return {
        success: true,
        response: OFFLINE_CHATBOT_RESPONSES.default.response,
        category: 'default',
        offline: true
    };
}

// Get offline water quality analysis
function getOfflineWaterQualityAnalysis(params) {
    const ph = params.ph;
    const temperature = params.temperature;
    const dissolvedOxygen = params.do;
    
    let overallStatus = 'Good';
    let issues = [];
    let priorityActions = [];
    
    // pH Analysis
    let phStatus = 'optimal';
    let phMessage = 'Water acidity is good. Keep checking regularly.';
    if (ph < 6.5) {
        phStatus = 'low';
        phMessage = 'Water is too sour (pH low). Add lime (chuna) at 50-100 kg per acre to balance it.';
        issues.push('pH low');
        priorityActions.push('Add lime (chuna) to reduce sourness');
        overallStatus = 'Warning';
    } else if (ph > 8.5) {
        phStatus = 'high';
        phMessage = 'Water is too sweet/alkaline (pH high). Change some water and add cow dung or leaves.';
        issues.push('pH high');
        priorityActions.push('Change some water and add cow dung/leaves');
        overallStatus = 'Warning';
    }
    
    // Temperature Analysis
    let tempStatus = 'optimal';
    let tempMessage = 'Water temperature is good for fish.';
    if (temperature < 20) {
        tempStatus = 'low';
        tempMessage = 'Water is too cold. Feed less - about half of normal.';
        issues.push('Temperature low');
        priorityActions.push('Feed less - about half of normal');
        overallStatus = 'Warning';
    } else if (temperature > 32) {
        tempStatus = 'high';
        tempMessage = 'Water is too hot. Turn on air pumps/aerators now.';
        issues.push('Temperature high');
        priorityActions.push('Turn on air pumps/aerators now');
        overallStatus = 'Warning';
    }
    
    // Dissolved Oxygen Analysis
    let oxygenStatus = 'not_tested';
    let oxygenMessage = 'Dissolved oxygen not tested';
    if (dissolvedOxygen !== null && dissolvedOxygen !== undefined) {
        if (dissolvedOxygen < 3) {
            oxygenStatus = 'critical';
            oxygenMessage = 'DANGER: Air in water is very low! Fish may die. Start aerators immediately!';
            issues.push('Oxygen critical');
            priorityActions.unshift('URGENT: Turn on air pumps immediately!');
            overallStatus = 'Critical';
        } else if (dissolvedOxygen < 4) {
            oxygenStatus = 'low';
            oxygenMessage = 'Air in water is low. Start aerators or change some water.';
            issues.push('Oxygen low');
            priorityActions.push('Start air pumps or change some water');
            overallStatus = 'Warning';
        } else {
            oxygenStatus = 'optimal';
            oxygenMessage = 'Air in water is good. Fish can breathe properly.';
        }
    }
    
    // Recommendations
    const recommendations = [
        "Check water daily, especially when weather changes",
        "Don't overfeed - uneaten food pollutes water",
        "Keep pond clean - remove dead fish and debris",
        "Change 10-15% water every week to keep it clean",
        "Write down your water test results to see patterns"
    ];
    
    return {
        overall_status: overallStatus,
        ph_analysis: {
            value: ph,
            status: phStatus,
            optimal_range: '6.5-8.5',
            message: phMessage
        },
        temperature_analysis: {
            value: temperature,
            status: tempStatus,
            optimal_range: '20-32°C',
            message: tempMessage
        },
        oxygen_analysis: {
            value: dissolvedOxygen,
            status: oxygenStatus,
            optimal_range: '4-8 mg/L',
            message: oxygenMessage
        },
        ammonia_analysis: {
            value: 0,
            status: 'optimal',
            optimal_range: '0-0.1 mg/L',
            message: 'Fish waste level is good (not tested)'
        },
        recommendations: recommendations,
        priority_actions: priorityActions,
        offline: true
    };
}

// Export functions
window.OfflineData = {
    initializeOfflineData,
    getOfflineDiseaseDiagnosis,
    getOfflineFeedingRecommendation,
    getOfflineChatbotResponse,
    getOfflineWaterQualityAnalysis,
    DISEASE_CACHE,
    FEEDING_GUIDELINES,
    WATER_QUALITY_PARAMS
};
