# ==== AI Engine Configuration ====
# This file contains all AI engine settings, model mappings, and Elasticsearch configuration

# ==== AI Engines List ====
AI_ENGINES = [
    "Gemini (Paid API)",
    "Ollama Local - gemma",
    "Ollama Local - llama",
    "Ollama Local - llava",
    "Ollama Cloud - deepseek-v3.1:671b",
    "Ollama Cloud - gpt-oss:20b",
    "Ollama Cloud - gpt-oss:120b",
    "Ollama Cloud - kimi-k2:1t",
]

# ==== Local Ollama Model Mapping ====
LOCAL_MODEL_MAP = {
    "Ollama Local - gemma": "gemma",
    "Ollama Local - llama": "llama3.2",
    "Ollama Local - llava": "llava",
}

# ==== Cloud Ollama Model Mapping ====
CLOUD_MODEL_MAP = {
    "Ollama Cloud - deepseek-v3.1:671b": "deepseek-v3.1:671b-cloud",
    "Ollama Cloud - gpt-oss:20b": "gpt-oss:20b-cloud",
    "Ollama Cloud - gpt-oss:120b": "gpt-oss:120b-cloud",
    "Ollama Cloud - kimi-k2:1t": "kimi-k2:1t-cloud",
}

# ==== Ollama Cloud Configuration ====
OLLAMA_CLOUD_HOST = "https://ollama.com"

# ==== Gemini Model Configuration ====
GENIE_MODEL = "gemini-2.5-flash"

# ==== Elasticsearch/Wazuh Configuration ====
# Default Base URL (Will be overridden by Customer Selection)
BASE_URL = "https://202.122.20.132:40304/"
server = "https://100.122.169.18"
port_number = 40304

# ==== Customer Configuration ====
CUSTOMERS = {
    "1": {
        "name": "OneExtel Pvt. Ltd.",
        "address": "123 Industrial Way, Sector 7, Metropolis , Mumbai",
        "url": "https://202.122.20.132:40304/" 
    },
    "2": {
        "name": "HiMedia Laboratories",
        "address": "Wagle Industrial Estate, Thane (West) - 400604, Maharashtra, India.",
        "url": "https://100.81.226.95:62006" # Duplicate for demo
    },
    "3": {
        "name": "Dovetail India",
        "address": "Dadar West, Mumbai, Maharashtra-400013, India",
        "url": "https://100.80.123.39:49024" # Duplicate for demo
    },
    "4": {
        "name": "J L Morison",
        "address": "Mumbai, Maharashtra, India",
        "url": "https://100.97.164.23:6015" # Duplicate for demo
    },
    "5": {
        "name": "Zenalystai",
        "address": "Bangalore, Karnataka, India",
        "url": "https://100.117.190.122:52103" # Duplicate for demo
    },
    "6": {
        "name": "Abu Dhabi Precast LLC",
        "address": "Abu Dhabi - United Arab Emirates",
        "url": "https://100.114.57.21:62006" # Duplicate for demo
    },
    "7": {
        "name": "Al Abeer",
        "address": "Abeer Medical Group",
        "url": "https://100.86.165.82:52019" 
    },
    "8": {
        "name": "ITI Finance",
        "address": "Mumbai, Maharashtra, India",
        "url": "https://100.120.189.63:62003/" 
    },
    "9": {
        "name": "Milan Labs",
        "address": "Navi Mumbai, Maharashtra, India",
        "url": "https://100.84.165.89:40059" 
    },
    "10": {
        "name": "Four Dimensions",
        "address": "Mumbai, Maharashtra, India",
        "url": "https://100.73.57.13:62018" 
    },
    "11": {
        "name": "Med Seven",
        "address": "Dubai - United Arab Emirates",
        "url": "https://100.89.149.31:61118" 
    },
    "12": {
        "name": "Alomeria",
        "address": "Abu Dhabi - United Arab Emirates",
        "url": "https://100.69.201.70:62014" 
    },
    "13": {
        "name": "MiAAT",
        "address": "",
        "url": "https://100.81.197.6:52000" 
    },
    "14": {
        "name": "Alpha Seven",
        "address": "Abu Dhabi - United Arab Emirates",
        "url": "https://100.111.42.60:40012" 
    },
    "15": {
        "name": "FlashNet",
        "address": "",
        "url": "https://100.72.245.126:62009" 
    },
}

# --- Define URL endpoints based on index patterns ---
# These are derived from your original script
URL_MAP = {
    "wazuh-alerts-*": f"{BASE_URL}/wazuh-alerts-*/_search",
    "metricbeat-*": f"{BASE_URL}/metricbeat-*/_search",
    "winlogbeat-*": f"{BASE_URL}/winlogbeat-*/_search",
    # Added based on your SOC.txt and NOC.txt files
    "wazuh-states-vulnerabilities-*": f"{BASE_URL}/wazuh-states-vulnerabilities-*/_search",
    "heartbeat-*": f"{BASE_URL}/heartbeat-*/_search",
    "nfm-1.0-*": f"{BASE_URL}/nfm-1.0-*/_search",
    "nidss-*": f"{BASE_URL}/nidss-*/_search",
    "lfm-1.0-*": f"{BASE_URL}/lfm-1.0-*/_search",
    # ==== AIM (Asset & Inventory Management) Indexes - ONLY 5 USED ====
    "wazuh-states-inventory-hardware-*": f"{BASE_URL}/wazuh-states-inventory-hardware-*/_search",
    "wazuh-states-inventory-protocols-*": f"{BASE_URL}/wazuh-states-inventory-protocols-*/_search",
    "wazuh-states-inventory-ports-*": f"{BASE_URL}/wazuh-states-inventory-ports-*/_search",
    "wazuh-states-inventory-networks-*": f"{BASE_URL}/wazuh-states-inventory-networks-*/_search",
    "wazuh-states-inventory-system-*": f"{BASE_URL}/wazuh-states-inventory-system-*/_search",
    "wazuh-states-inventory-groups-*": f"{BASE_URL}/wazuh-states-inventory-groups-*/_search",
    "wazuh-states-inventory-hardware-*": f"{BASE_URL}/wazuh-states-inventory-hardware-*/_search",
    "wazuh-states-inventory-hotfixes-*": f"{BASE_URL}/wazuh-states-inventory-hotfixes-*/_search",
    "wazuh-states-inventory-interfaces-*": f"{BASE_URL}/wazuh-states-inventory-interfaces-*/_search",
    "wazuh-states-inventory-networks-*": f"{BASE_URL}/wazuh-states-inventory-networks-*/_search",
    "wazuh-states-inventory-packages-*": f"{BASE_URL}/wazuh-states-inventory-packages-*/_search",
    "wazuh-states-inventory-ports-*": f"{BASE_URL}/wazuh-states-inventory-ports-*/_search",
    "wazuh-states-inventory-browser-extensions-*": f"{BASE_URL}/wazuh-states-inventory-browser-extensions-*/_search",
    "wazuh-states-inventory-system-*": f"{BASE_URL}/wazuh-states-inventory-system-*/_search",
    "wazuh-states-inventory-users-*": f"{BASE_URL}/wazuh-states-inventory-users-*/_search",
    "wazuh-states-inventory-services-*": f"{BASE_URL}/wazuh-states-inventory-services-*/_search",
    "wazuh-states-inventory-processes-*": f"{BASE_URL}/wazuh-states-inventory-processes-*/_search"

}

# ==== Query Database (Parsed from your SOC.txt, NOC.txt, CSPM.txt) ====
# This structure drives the entire conditional logic.
# *** MODIFICATION: Added "key_field" to each entry for Step 3c filtering ***
QUERY_MAP = {
    "SOC (Security Operations Center)": {
        "EDR (Endpoint Detection and Response)": [
                        {
                "name": "🚨Critical - Security Events", 
                "index": "wazuh-alerts-*", 
                "query": 'rule.level: [15 TO 40] AND NOT rule.groups: "vulnerability-detector" AND NOT rule.groups: "office365" AND NOT data.vulnerability.package.name: "Wazuh Agent" AND NOT agent.id: "000"', 
                "fields": ['agent.ip', 'agent.name', 'rule.description', 'rule.mitre.tactic', 'rule.mitre.id', 'rule.level', '@timestamp'], 
                "key_field": "agent.name"
            },
                        
            {
                "name": "🚨High - Security Events", 
                "index": "wazuh-alerts-*", 
                "query": 'rule.level: [12 TO 14] AND NOT rule.groups: "vulnerability-detector" AND NOT rule.groups: "office365" AND NOT data.vulnerability.package.name: "Wazuh Agent" AND NOT agent.id: "000"', 
                "fields": ['agent.ip', 'agent.name', 'rule.description', 'rule.mitre.tactic', 'rule.mitre.id', 'rule.level', '@timestamp'], 
                "key_field": "agent.name"
            },
            
            {
                "name": "🔥Critical - Brute Force - Remote", 
                "index": "wazuh-alerts-*", 
                "query": '(rule.mitre.technique: "Brute Force") AND (_exists_:data.win.eventdata.ipAddress OR _exists_:data.srcip) AND NOT data.win.eventdata.ipAddress: "127.0.0.1" AND NOT data.win.eventdata.ipAddress: "::1" AND NOT data.vulnerability.package.name: "Wazuh Agent" AND NOT agent.id: "000"', 
                "fields": ['agent.ip', 'agent.name', 'data.win.eventdata.ipAddress', 'data.win.eventdata.logonProcessName', 'data.win.eventdata.logonType', 'data.win.eventdata.targetUserName', 'rule.description', 'rule.mitre.technique', 'GeoLocation.country_name', '@timestamp'], 
                "key_field": "agent.name"
            },
            {
                "name": "🔥High - Brute Force - Local", 
                "index": "wazuh-alerts-*", 
                "query": '(rule.mitre.technique: "Brute Force") AND NOT rule.groups: "office365" AND NOT data.vulnerability.package.name: "Wazuh Agent" AND NOT agent.id: "000"', 
                "fields": ['agent.name', 'agent.ip', 'data.win.eventdata.ipAddress', 'data.win.eventdata.logonProcessName', 'data.win.eventdata.logonType', 'data.win.eventdata.targetUserName', 'rule.description', 'rule.mitre.technique', 'GeoLocation.country_name', 'rule.level', '@timestamp'], 
                "key_field": "agent.name"
            },
           
            
           
            {"name": "🕵️ Medium - Auth Failures - Local", "index": "wazuh-alerts-*", "query": '(rule.groups:("authentication_failed" OR "authentication_failures")) AND NOT agent.id: "000"', "fields": ['agent.name', 'agent.ip', 'data.win.eventdata.ipAddress', 'data.win.eventdata.logonProcessName', 'data.win.eventdata.logonType', 'data.win.eventdata.targetUserName', 'rule.description', 'rule.mitre.technique', 'GeoLocation.country_name', 'rule.level', 'timestamp'], "key_field": "agent.name"},
            {"name": "🕵️ High - Brute Force - Local", "index": "wazuh-alerts-*", "query": '(rule.mitre.technique: "Brute Force") AND NOT agent.id: 000', "fields": ['agent.name', 'agent.ip', 'data.win.eventdata.ipAddress', 'data.win.eventdata.logonProcessName', 'data.win.eventdata.logonType', 'data.win.eventdata.targetUserName', 'rule.description', 'rule.mitre.technique', 'GeoLocation.country_name', 'rule.level', '@timestamp'], "key_field": "agent.name"},
            {"name": "🕵️ Medium - EDR EPP - Error", "index": "wazuh-alerts-*", "query": '(rule.groups: windows_defender) AND (NOT agent.id: 000) AND data.win.system.severityValue: ERROR', "fields": ['agent.name', 'agent.ip', 'rule.description', 'data.win.eventdata.threat Name', 'data.win.eventdata.type Name', 'data.win.system.severityValue', 'data.win.eventdata.path', 'rule.level', '@timestamp'], "key_field": "agent.name"},
            {"name": "🕵️ Critical - EDR EPP", "index": "wazuh-alerts-*", "query": '(rule.groups: windows_defender) AND (NOT agent.id: 000) AND rule.level: [15 TO 20]', "fields": ['agent.name', 'agent.ip', 'rule.description', 'data.win.eventdata.threat Name', 'data.win.eventdata.type Name', 'data.win.system.severityValue', 'data.win.eventdata.path', 'rule.level', '@timestamp'], "key_field": "agent.name"},
            
        ],
        "NDR (Network Detection and Response)": [
            {"name": "🛡️ SOC NDR - NFM AID Threat-IP", "index": "nfm-1.0-*", "query": '_exists_:flow.rep_tags', "fields": ['client.ip', 'client.geo.city_name', 'client.geo.country_name', 'server.ip', 'server.geo.city_name', 'server.geo.country_name', 'flow.service_name', 'client.as.organization.name', '@timestamp'], "key_field": None},
            {"name": "🛡️ SOC NDR - NIDS Signature Attack", "index": "nidss-*", "query": '_exists_:alert.signature', "fields": ['src_ip', 'geoip.city_name', 'dest_ip', 'app_proto', 'alert.severity', 'alert.category', 'alert.signature', '@timestamp', 'geoip.country_name'], "key_field": None},
        ],
        
        "Vulnerability": [
            {
                "name": "🔴 Critical OS Vulnerability", 
                "index": "wazuh-states-vulnerabilities-*", 
                "query": 'vulnerability.severity: Critical AND (NOT vulnerability.package.name: "Wazuh Agent") AND (NOT agent.id: 000) AND vulnerability.category: OS', 
                "fields": ['agent.name', 'vulnerability.severity', 'vulnerability.score.base', 'vulnerability.id', 'vulnerability.description', 'vulnerability.reference', 'host.os.name', 'host.os.version', 'vulnerability.package.name', 'vulnerability.category'], 
                "key_field": "agent.name"
            },
            {
                "name": "🟠 High OS Vulnerability", 
                "index": "wazuh-states-vulnerabilities-*", 
                "query": 'vulnerability.severity: High AND (NOT vulnerability.package.name: "Wazuh Agent") AND (NOT agent.id: 000) AND vulnerability.category: OS', 
                "fields": ['agent.name', 'vulnerability.severity', 'vulnerability.score.base', 'vulnerability.id', 'vulnerability.description', 'vulnerability.reference', 'host.os.name', 'host.os.version', 'vulnerability.package.name', 'vulnerability.category', 'vulnerability.detected_at'], 
                "key_field": "agent.name"
            },
            {
                "name": "📦 Critical 3rd Party Vuln", 
                "index": "wazuh-states-vulnerabilities-*", 
                "query": 'vulnerability.severity: Critical AND (NOT vulnerability.package.name: "Wazuh Agent") AND (NOT agent.id: 000) AND vulnerability.category: Packages', 
                "fields": ['agent.name', 'vulnerability.severity', 'vulnerability.score.base', 'vulnerability.id', 'vulnerability.description', 'vulnerability.reference', 'host.os.name', 'host.os.version', 'vulnerability.package.name', 'vulnerability.category', '@timestamp'], 
                "key_field": "agent.name"
            },
            {
                "name": "📦 High 3rd Party Vuln", 
                "index": "wazuh-states-vulnerabilities-*", 
                "query": 'vulnerability.severity: High AND (NOT vulnerability.package.name: "Wazuh Agent") AND (NOT agent.id: 000) AND vulnerability.category: Packages', 
                "fields": ['agent.name', 'vulnerability.severity', 'vulnerability.score.base', 'vulnerability.id', 'vulnerability.description', 'vulnerability.reference', 'host.os.name', 'host.os.version', 'vulnerability.package.name', 'vulnerability.category', '@timestamp'], 
                "key_field": "agent.name"
            },
            {
                "name": "✅ Critical Vuln Solved", 
                "index": "wazuh-alerts-*", 
                "query": 'data.vulnerability.severity: Critical AND data.vulnerability.status: Solved AND (NOT data.vulnerability.package.name: "Wazuh Agent") AND (NOT agent.id: 000) AND data.vulnerability.type: Packages', 
                "fields": ['agent.name', 'data.vulnerability.severity', 'data.vulnerability.score.base', 'data.vulnerability.package.name', 'data.vulnerability.status', 'rule.description', '@timestamp'], 
                "key_field": "agent.name"
            },
            {
                "name": "✅ High Vuln Solved", 
                "index": "wazuh-alerts-*", 
                "query": 'data.vulnerability.severity: High AND data.vulnerability.status: Solved AND (NOT data.vulnerability.package.name: "Wazuh Agent") AND (NOT agent.id: 000) AND data.vulnerability.type: Packages', 
                "fields": ['agent.name', 'data.vulnerability.severity', 'data.vulnerability.score.base', 'data.vulnerability.package.name', 'data.vulnerability.status', 'rule.description', '@timestamp'], 
                "key_field": "agent.name"
            } ,
            
             
            {
            "name": "❌ CIS-CAT Failed Checks",
            "index": "wazuh-alerts-*",
            "query": 'rule.groups: sca AND data.sca.check.result: failed AND NOT agent.id: 000 AND NOT data.sca.check.result: "Not Applicable"', 
            "fields": ['agent.name', 'data.sca.check.title', 'data.sca.check.result', 'data.sca.check.previous_result', 'data.sca.scan_id', 'rule.description', '@timestamp'],
            "key_field": "agent.name"
            } ,
            {
            "name": "📊 Total CIS-CAT Checks", 
            "index": "wazuh-alerts-*",
            "query": '(rule.groups: sca) AND ((data.sca.check.result: failed AND NOT agent.id: 000) OR (data.sca.check.result: passed AND NOT agent.id: 000))',
            "fields": ['agent.name', 'data.sca.check.title', 'data.sca.check.result', 'data.sca.scan_id', 'rule.description', '@timestamp'],
            "key_field": "agent.name"
            }
            
        ] ,
        "Windows Audit": [
            {"name": "🪟 WSA Critical", "index": "winlogbeat-*", "query": 'log.level: "critical"', "fields": ['event.provider', 'host.hostname', 'host.ip', 'host.mac', 'host.name', 'host.os.name', 'log.level', 'winlog.channel', 'message', '@timestamp'], "key_field": "host.name"},
            {"name": "🪟 WSA Error", "index": "winlogbeat-*", "query": 'log.level: "error"', "fields": ['event.provider', 'host.hostname', 'host.ip', 'host.mac', 'host.name', 'host.os.name', 'log.level', 'winlog.channel', 'message', '@timestamp'], "key_field": "host.name"},
            {"name": "🪟 WSA Warning", "index": "winlogbeat-*", "query": 'log.level: "warning"', "fields": ['event.provider', 'host.hostname', 'host.ip', 'host.mac', 'host.name', 'host.os.name', 'log.level', 'winlog.channel', 'message', '@timestamp'], "key_field": "host.name"},
            {"name": "🪟 WSA Information", "index": "winlogbeat-*", "query": 'log.level: "information"', "fields": ['event.provider', 'host.hostname', 'host.ip', 'host.mac', 'host.name', 'host.os.name', 'log.level', 'winlog.channel', 'message', '@timestamp'], "key_field": "host.name"}
        ] 
    },
    "NOC (Network Operation Center)": {
        "Uptime": [
            {"name": "⏱️ NOC Uptime port Alerts", "index": "heartbeat-*", "query": 'monitor.type: tcp', "fields": ['monitor.id', 'monitor.name', 'monitor.ip', 'new_value', '@timestamp'], "key_field": "monitor.name"},
            {"name": "⏱️ NOC Uptime WEB Alert", "index": "heartbeat-*", "query": 'monitor.type: http', "fields": ['monitor.id', 'monitor.name', 'monitor.ip', 'new_value', '@timestamp'], "key_field": "monitor.name"},
            {"name": "⏱️ NOC Uptime HOST Alert", "index": "heartbeat-*", "query": 'monitor.type: icmp', "fields": ['monitor.id', 'monitor.name', 'monitor.ip', 'new_value', '@timestamp'], "key_field": "monitor.name"},
        ],
        "AIM (Asset and Inventory Management)": [

    # --- Inventory Groups ---
    {
        "name": "👥 AIM - Inventory Groups",
        "index": "wazuh-states-inventory-groups-*",
        "query": "_exists_:group.name",
        "fields": [
            "agent.id",
            "agent.name",
            "agent.version",
            "group.name",
            "group.description",
            "group.id",
            "group.uuid",
            "group.is_hidden"
        ],
        "key_field": "group.name"
    },

    # --- Inventory Hardware ---
    {
        "name": "💻 AIM - Inventory Hardware",
        "index": "wazuh-states-inventory-hardware-*",
        "query": "_exists_:host.cpu.cores",
        "fields": [
            "agent.id",
            "agent.name",
            "host.cpu.cores",
            "host.cpu.name",
            "host.cpu.speed",
            "host.memory.free",
            "host.memory.total",
            "host.memory.usage",
            "host.memory.used",
            "host.serial_number"
        ],
        "key_field": "agent.name"
    },

    # --- Inventory Hotfixes ---
    {
        "name": "🧩 AIM - Inventory Hotfixes",
        "index": "wazuh-states-inventory-hotfixes-*",
        "query": "_exists_:package.hotfix.name",
        "fields": [
            "agent.id",
            "agent.name",
            "package.hotfix.name"
        ],
        "key_field": "package.hotfix.name"
    },

    # --- Inventory Interfaces ---
    {
        "name": "🔌 AIM - Inventory Interfaces",
        "index": "wazuh-states-inventory-interfaces-*",
        "query": "_exists_:interface.name",
        "fields": [
            "agent.id",
            "agent.name",
            "host.mac",
            "interface.name",
            "interface.state",
            "interface.type",
            "interface.mtu",
            "host.network.egress.bytes",
            "host.network.ingress.bytes"
        ],
        "key_field": "interface.name"
    },

    # --- Inventory Networks ---
    {
        "name": "🌐 AIM - Inventory Networks",
        "index": "wazuh-states-inventory-networks-*",
        "query": "_exists_:network.ip",
        "fields": [
            "agent.id",
            "agent.name",
            "interface.name",
            "network.ip",
            "network.netmask",
            "network.type"
        ],
        "key_field": "network.ip"
    },

    # --- Inventory Packages ---
    {
        "name": "📦 AIM - Inventory Packages",
        "index": "wazuh-states-inventory-packages-*",
        "query": "_exists_:package.name",
        "fields": [
            "agent.id",
            "agent.name",
            "package.name",
            "package.version",
            "package.vendor"
        ],
        "key_field": "package.name"
    },

    # --- Inventory Ports ---
    {
        "name": "🚪 AIM - Inventory Ports",
        "index": "wazuh-states-inventory-ports-*",
        "query": "_exists_:source.port",
        "fields": [
            "agent.id",
            "agent.name",
            "source.ip",
            "source.port",
            "destination.ip",
            "destination.port",
            "network.transport",
            "interface.state",
            "process.name",
            "process.pid"
        ],
        "key_field": "source.port"
    },

    # --- Inventory Protocols ---
    {
        "name": "📡 AIM - Inventory Protocols",
        "index": "wazuh-states-inventory-ports-*",
        "query": "_exists_:network.transport",
        "fields": [
            "agent.id",
            "agent.name",
            "network.transport",
            "source.port",
            "destination.port"
        ],
        "key_field": "network.transport"
    },

    # --- Inventory Browser Extensions ---
    {
        "name": "🌍 AIM - Inventory Browser Extensions",
        "index": "wazuh-states-inventory-browser-extensions-*",
        "query": "_exists_:package.name",
        "fields": [
            "agent.id",
            "agent.name",
            "browser.name",
            "browser.profile.name",
            "package.name",
            "package.version",
            "package.type"
        ],
        "key_field": "agent.name"
    },

    # --- Inventory System ---
    {
        "name": "🖥️ AIM - Inventory System",
        "index": "wazuh-states-inventory-system-*",
        "query": "_exists_:host.os.name",
        "fields": [
            "agent.id",
            "agent.name",
            "host.hostname",
            "host.architecture",
            "host.os.name",
            "host.os.version",
            "host.os.platform",
            "host.os.kernel.name",
            "host.os.kernel.release"
        ],
        "key_field": "host.os.name"
    },

    # --- Inventory Users ---
    {
        "name": "🧍‍♂️ AIM - Inventory Users",
        "index": "wazuh-states-inventory-users-*",
        "query": "_exists_:user.name",
        "fields": [
            "agent.id",
            "agent.name",
            "user.name",
            "user.domain",
            "user.id",
            "user.state"
        ],
        "key_field": "user.name"
    },

    # --- Inventory Services ---
    {
        "name": "⚙️ AIM - Inventory Services",
        "index": "wazuh-states-inventory-services-*",
        "query": "_exists_:service.name",
        "fields": [
            "agent.id",
            "agent.name",
            "service.name",
            "service.id",
            "service.state",
            "service.description",
            "service.start_type",
            "process.executable",
            "process.user.name"
        ],
        "key_field": "service.name"
    },

    # --- Inventory Processes ---
    {
        "name": "🔧 AIM - Inventory Processes",
        "index": "wazuh-states-inventory-processes-*",
        "query": "_exists_:process.name",
        "fields": [
            "agent.id",
            "agent.name",
            "process.name",
            "process.pid",
            "process.parent.pid",
            "process.command_line",
            "process.start"
        ],
        "key_field": "process.name"
    }





        ],
        "LFM (Log File Management)": [
            {"name": "🆘 NOC LFM - Emergency", "index": "lfm-1.0-*", "query": '(log.severity: emergency) AND (NOT node.hostname: localhost) AND (NOT agent.id: 000)', "fields": ['node.hostname', 'log.severity', 'log.process', 'log.message', '@timestamp'], "key_field": "node.hostname"},
            {"name": "⚠️ NOC LFM - Alert", "index": "lfm-1.0-*", "query": '(log.severity: alert) AND (NOT node.hostname: localhost) AND (NOT agent.id: 000)', "fields": ['node.hostname', 'log.severity', 'log.process', 'log.message', '@timestamp'], "key_field": "node.hostname"},
            {"name": "🔥 NOC LFM - Critical", "index": "lfm-1.0-*", "query": '(((log.severity: emergency) AND (log.severity: alert)) OR (log.severity: critical)) AND (NOT node.hostname: localhost) AND (NOT agent.id: 000) AND (NOT log.message: "[Unit test]")', "fields": ['node.hostname', 'log.severity', 'log.process', 'log.message', '@timestamp'], "key_field": "node.hostname"},
            {"name": "🚫 NOC LFM - Error", "index": "lfm-1.0-*", "query": '(log.severity: error) AND (NOT node.hostname: localhost) AND (NOT agent.id: 000)', "fields": ['node.hostname', 'log.severity', 'log.process', 'log.message', '@timestamp'], "key_field": "node.hostname"},
            {"name": "📁 NOC LFM - Syslog File Access", "index": "lfm-1.0-*", "query": '(_exists_:xIoTz_LFM_User)', "fields": ['node.hostname', 'log.severity', 'log.process', 'log.message', '@timestamp'], "key_field": "node.hostname"},
        ]
    },
    "CSPM (Cloud Security Posture Management)": {
        "O365": [
          {
            "name": "📄 O365 Critical",
            "index": "wazuh-alerts-*",
            "query": "rule.groups: \"office365\" AND (rule.level: [15 TO *] AND (NOT data.office365.Workload: ThreatIntelligence)) AND NOT data.office365.UserId:(\"Not Available\" OR \"app@sharepoint\") AND NOT GeoLocation.country_name:(\"United Arab Emirates\" OR \"India\" OR \"Australia\" OR \"Singapore\" OR \"New Zealand\" OR \"Malaysia\" OR \"Egypt\" OR \"Saudi Arabia\")",
            "fields": [
                "data.office365.UserId",
                "data.office365.ClientIPAddress",
                "data.office365.Operation",
                "data.office365.Subscription",
                "GeoLocation.country_name",
                "GeoLocation.region_name",
                "GeoLocation.city_name",
                "rule.level",
                "rule.description"
            ],
            "key_field": "data.office365.UserId"
        },
        {
            "name": "📄 O365 Suspicious Extensions",
            "index": "wazuh-alerts-*",
            "query": "rule.groups:\"office365\" AND (data.office365.Operation:\"SendOnBehalf\" OR data.office365.Operation:\"Send\") AND (data.office365.Item.Attachments:(*.exe OR *.bat OR *.js OR *.vbs OR *.scr OR *.dll OR *.ps1 OR *.cmd)) AND NOT data.office365.UserId:(\"Not Available\" OR \"app@sharepoint\") AND NOT GeoLocation.country_name:(\"United Arab Emirates\" OR \"India\" OR \"Australia\" OR \"Singapore\" OR \"New Zealand\" OR \"Malaysia\" OR \"Egypt\" OR \"Saudi Arabia\")",
            "fields": [
                "data.office365.ClientIPAddress",
                "data.office365.UserId",
                "data.office365.Item.Attachments",
                "data.office365.Item.Subject",
                "GeoLocation.country_name",
                "data.office365.Item.ParentFolder.Path",
                "rule.level",
                "rule.description"
            ],
            "key_field": "data.office365.UserId"
        },
        {
            "name": "📄 O365 Login",
            "index": "wazuh-alerts-*",
            "query": "rule.groups: \"office365\" AND (data.office365.Workload: AzureActiveDirectory) AND (data.office365.Operation: UserLoggedIn) AND NOT data.office365.UserId:(\"Not Available\" OR \"app@sharepoint\") AND NOT GeoLocation.country_name:(\"United Arab Emirates\" OR \"India\" OR \"Australia\" OR \"Singapore\" OR \"New Zealand\" OR \"Malaysia\" OR \"Egypt\" OR \"Saudi Arabia\")",
            "fields": [
                "data.office365.UserId",
                "data.office365.Operation",
                "data.office365.LogonError",
                "data.office365.Workload",
                "GeoLocation.country_name",
                "GeoLocation.region_name",
                "GeoLocation.city_name",
                "data.office365.ClientIP",
                "data.office365.DeviceProperties",
                "rule.level",
                "rule.description"
            ],
            "key_field": "data.office365.UserId"
        },
        {
            "name": "📄 O365 Threat Intel",
            "index": "wazuh-alerts-*",
            "query": "rule.groups:\"office365\" AND data.office365.Workload:ThreatIntelligence AND NOT data.office365.UserId:(\"Not Available\" OR \"app@sharepoint\") AND NOT GeoLocation.country_name:(\"United Arab Emirates\" OR \"India\" OR \"Australia\" OR \"Singapore\" OR \"New Zealand\" OR \"Malaysia\" OR \"Egypt\" OR \"Saudi Arabia\")",
            "fields": [
                "data.office365.Recipients",
                "data.office365.P1Sender",
                "data.office365.P2Sender",
                "data.office365.DetectionMethod",
                "data.office365.LatestDeliveryLocation",
                "data.office365.Policy",
                "rule.level",
                "rule.description"
            ],
            "key_field": "data.office365.UserId"
        },
        {
            "name": "📄 O365 Login Failures",
            "index": "wazuh-alerts-*",
            "query": "rule.groups: \"office365\" AND (data.office365.Workload: AzureActiveDirectory) AND (data.office365.Operation: UserLoginFailed) AND NOT data.office365.UserId:(\"Not Available\" OR \"app@sharepoint\") AND NOT GeoLocation.country_name:(\"United Arab Emirates\" OR \"India\" OR \"Australia\" OR \"Singapore\" OR \"New Zealand\" OR \"Malaysia\" OR \"Egypt\" OR \"Saudi Arabia\")",
            "fields": [
                "data.office365.UserId",
                "data.office365.Operation",
                "data.office365.LogonError",
                "data.office365.Workload",
                "GeoLocation.country_name",
                "GeoLocation.region_name",
                "GeoLocation.city_name",
                "data.office365.ClientIP",
                "data.office365.DeviceProperties",
                "rule.level",
                "rule.description"
            ],
            "key_field": "data.office365.UserId"
        },
        {
            "name": "📄 O365 Files Access",
            "index": "wazuh-alerts-*",
            "query": "rule.groups: \"office365\" AND (data.office365.Workload: OneDrive) AND (data.office365.Operation: FileAccessed) AND NOT data.office365.UserId:(\"Not Available\" OR \"app@sharepoint\") AND NOT GeoLocation.country_name:(\"United Arab Emirates\" OR \"India\" OR \"Australia\" OR \"Singapore\" OR \"New Zealand\" OR \"Malaysia\" OR \"Egypt\" OR \"Saudi Arabia\")",
            "fields": [
                "data.office365.UserId",
                "data.office365.SourceFileName",
                "data.office365.SiteUrl",
                "data.office365.Workload",
                "GeoLocation.country_name",
                "GeoLocation.region_name",
                "GeoLocation.city_name",
                "data.office365.ClientIP",
                "data.office365.DeviceProperties",
                "rule.level",
                "rule.description"
            ],
            "key_field": "data.office365.UserId"
        }
        ]
    }
}

# ==== Entity-Centric Prototype Configuration ====
# These rules were derived from the live mappings and samples.  They deliberately
# distinguish an endpoint identity from a user observed on that endpoint.
ENTITY_RESOLUTION = {
    "event_window": {"start": "now-1d/d", "end": "now/d"},
    "vulnerability_window_days": 730,
    "discovery_terms_size": 1000,
    "record_link_sample_size": 1000,
    "summary_max_hits": 10000,
    "ignored_identity_values": {
        "", "-", "none", "not available", "unknown", "localhost",
        "system", "local service", "network service", "nt authority",
    },
    # Only these controlled hostname transformations can automatically merge
    # aliases.  Generic edit-distance matches are displayed for review instead.
    "safe_hostname_prefixes": ("host-", "host_"),
    "safe_hostname_domains": ("local", "lan", "corp", "company", "support"),
    "review_only_suffixes": ("-xoc",),
    # A UPN and a device name are not aliases.  The following constrained
    # convention can, however, establish a high-confidence real-world entity
    # when a managed endpoint encodes the UPN local part as its own name segment,
    # e.g. harleen@xiotz.support -> 51-xiotz-harleen-dell.  These values
    # deliberately rule out short/common tokens and loose substring matching.
    "upn_device_token_link": {
        "minimum_user_token_length": 5,
        "minimum_device_name_segments": 3,
    },
    # Entity discovery must not be limited to only high-risk summary rows.  The
    # O365 summary filters intentionally exclude routine/allow-listed activity,
    # but those records still carry the authoritative CSPM UPN needed to relate
    # a user to their managed endpoint.  These sources enrich the entity map;
    # they do not add a new table or change the existing summary queries.
    "discovery_sources": [
        {
            "category": "CSPM (Cloud Security Posture Management)",
            "subcategory": "O365",
            "index": "wazuh-alerts-*",
            "query": 'rule.groups: "office365" AND _exists_:data.office365.UserId',
        },
    ],
    # These are direct, deterministic identity-to-device evidence types.  Their
    # profiles are presented as one investigation entity.  Review-only fuzzy
    # matches are deliberately excluded.
    "merge_relationship_reasons": (
        "same normalized alias",
        "O365 sign-in device",
        "UPN user token in managed device name (high confidence)",
    ),
    "field_rules": [
        {"index_prefix": "wazuh-alerts-", "field": "agent.name", "aggregation_field": "agent.name", "role": "system_alias"},
        {"index_prefix": "wazuh-alerts-", "field": "agent.id", "aggregation_field": "agent.id", "role": "system_id"},
        {"index_prefix": "wazuh-alerts-", "field": "agent.ip", "aggregation_field": "agent.ip", "role": "network_signal"},
        {"index_prefix": "wazuh-alerts-", "field": "data.os.hostname", "aggregation_field": "data.os.hostname", "role": "system_alias"},
        {"index_prefix": "wazuh-alerts-", "field": "data.win.system.computer", "aggregation_field": "data.win.system.computer", "role": "system_alias"},
        {"index_prefix": "wazuh-alerts-", "field": "data.win.eventdata.targetUserName", "aggregation_field": "data.win.eventdata.targetUserName", "role": "endpoint_user"},
        {"index_prefix": "wazuh-alerts-", "field": "data.office365.UserId", "aggregation_field": "data.office365.UserId", "role": "person_alias"},
        {"index_prefix": "winlogbeat-", "field": "host.name", "aggregation_field": "host.name.keyword", "role": "system_alias"},
        {"index_prefix": "winlogbeat-", "field": "host.hostname", "aggregation_field": "host.hostname.keyword", "role": "system_alias"},
        {"index_prefix": "winlogbeat-", "field": "host.id", "aggregation_field": "host.id.keyword", "role": "system_id"},
        {"index_prefix": "winlogbeat-", "field": "host.mac", "aggregation_field": "host.mac.keyword", "role": "system_id"},
        {"index_prefix": "winlogbeat-", "field": "host.ip", "aggregation_field": "host.ip.keyword", "role": "network_signal"},
        {"index_prefix": "winlogbeat-", "field": "winlog.user.name", "aggregation_field": "winlog.user.name.keyword", "role": "endpoint_user"},
        {"index_prefix": "heartbeat-", "field": "monitor.name", "aggregation_field": "monitor.name", "role": "monitor_alias"},
        {"index_prefix": "heartbeat-", "field": "monitor.id", "aggregation_field": "monitor.id", "role": "monitor_id"},
        {"index_prefix": "heartbeat-", "field": "monitor.ip", "aggregation_field": "monitor.ip", "role": "network_signal"},
        {"index_prefix": "lfm-", "field": "node.hostname", "aggregation_field": "node.hostname.keyword", "role": "system_alias"},
        {"index_prefix": "lfm-", "field": "node.ipaddr", "aggregation_field": "node.ipaddr.keyword", "role": "network_signal"},
        {"index_prefix": "wazuh-states-inventory-", "field": "agent.name", "aggregation_field": "agent.name", "role": "system_alias"},
        {"index_prefix": "wazuh-states-inventory-", "field": "agent.id", "aggregation_field": "agent.id", "role": "system_id"},
        {"index_prefix": "wazuh-states-inventory-", "field": "agent.host.ip", "aggregation_field": "agent.host.ip", "role": "network_signal"},
        {"index_prefix": "wazuh-states-inventory-", "field": "host.hostname", "aggregation_field": "host.hostname", "role": "system_alias"},
        {"index_prefix": "wazuh-states-inventory-", "field": "host.mac", "aggregation_field": "host.mac", "role": "system_id"},
        {"index_prefix": "wazuh-states-inventory-", "field": "user.name", "aggregation_field": "user.name", "role": "endpoint_user"},
        {"index_prefix": "wazuh-states-vulnerabilities-", "field": "agent.name", "aggregation_field": "agent.name", "role": "system_alias"},
        {"index_prefix": "wazuh-states-vulnerabilities-", "field": "agent.id", "aggregation_field": "agent.id", "role": "system_id"},
        {"index_prefix": "nidss-", "field": "dhcp.hostname", "aggregation_field": "dhcp.hostname.keyword", "role": "system_alias"},
        {"index_prefix": "nidss-", "field": "src_ip", "aggregation_field": "src_ip", "role": "network_signal"},
        {"index_prefix": "nidss-", "field": "dest_ip", "aggregation_field": "dest_ip", "role": "network_signal"},
    ],
}
