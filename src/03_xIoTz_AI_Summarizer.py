import json
import requests
try:
    import google.generativeai as genai
except ImportError:  # The entity prototype is deterministic and needs no LLM SDK.
    genai = None
from textwrap import shorten
import sys
import importlib
import hashlib
import re
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

# Suppress only the single InsecureRequestWarning from verify=False
import urllib3
from urllib3.exceptions import InsecureRequestWarning
urllib3.disable_warnings(InsecureRequestWarning)

# ==== Import Configuration ====
_config = importlib.import_module("01_xIoTz_AI_Config")
GENIE_MODEL = _config.GENIE_MODEL
BASE_URL = _config.BASE_URL
server = _config.server
port_number = _config.port_number
URL_MAP = _config.URL_MAP
QUERY_MAP = _config.QUERY_MAP
ENTITY_RESOLUTION = _config.ENTITY_RESOLUTION

# ==== Helper Functions for User Prompts ====
def prompt_for_selection(options_dict, prompt_title):
    """Prompts the user to select one item from a dictionary of options."""
    print(f"\n--- {prompt_title} ---")
    options_list = list(options_dict.keys())
    for i, option in enumerate(options_list):
        print(f" [{i+1}] {option}")
    while True:
        try:
            choice = input(f"👉 Select an option (1-{len(options_list)}): ").strip()
            if not choice.isdigit() or not 1 <= int(choice) <= len(options_list):
                raise ValueError
            return options_dict[options_list[int(choice)-1]]
        except ValueError:
            print(f"⚠️ Invalid input. Please enter a number between 1 and {len(options_list)}.")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Exiting.")
            sys.exit(0)

def prompt_for_multiple_selections(options_list, prompt_title, key_name=None):
    """Prompts the user to select one or more items from a list."""
    print(f"\n--- {prompt_title} ---")
    if not options_list:
        print(" No options available.")
        return []
    print(" [0] ALL")
    for i, option in enumerate(options_list):
        display_name = option[key_name] if key_name else option
        print(f" [{i+1}] {display_name}")
    while True:
        try:
            choices_str = input(f"👉 Select one or more (e.g., 1, 3, 4) or 0 for ALL: ").strip()
            if not choices_str:
                raise ValueError
            if choices_str == '0':
                # Special case: Return a list that signifies "ALL"
                # We return the original list to distinguish from an empty selection
                return options_list
            choice_indices = [int(c.strip()) for c in choices_str.split(',')]
            if any(not 1 <= c <= len(options_list) for c in choice_indices):
                raise ValueError
            selected = [options_list[i-1] for i in choice_indices]
            # Check if user selected ALL by manually entering all numbers
            if len(selected) == len(options_list):
                return options_list # Treat as "ALL"
            return selected
        except ValueError:
            print(f"⚠️ Invalid input. Please enter comma-separated numbers between 1 and {len(options_list)}, or 0 for ALL.")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Exiting.")
            sys.exit(0)

def prompt_for_days():
    """Prompts the user to select a number of days."""
    options = [1, 7, 30, 90]
    print(f"\n--- Step 4: Select Time Range ---")
    for i, day in enumerate(options):
        print(f" [{i+1}] {day} day(s)")
    while True:
        try:
            choice = input(f"👉 Select a time range (1-{len(options)}): ").strip()
            if not choice.isdigit() or not 1 <= int(choice) <= len(options):
                raise ValueError
            return options[int(choice)-1]
        except ValueError:
            print(f"⚠️ Invalid input. Please enter a number between 1 and {len(options)}.")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Exiting.")
            sys.exit(0)

# *** MODIFIED FUNCTION: Fetches unique values and returns the field that WORKED ***
def fetch_unique_values(key_field, relevant_queries, days_to_query, USERNAME, PASSWORD):
    """Fetches unique values for a field using an ES aggregation."""
    print(f" Fetching unique values for '{key_field}'...")
    # Find all unique indices and queries that use this key_field
    relevant_indices = sorted(list(set(q["index"] for q in relevant_queries if q.get("key_field") == key_field)))
    query_strings = [f"({q['query']})" for q in relevant_queries if q.get("key_field") == key_field]
    if not relevant_indices or not query_strings:
        print(f" No relevant queries found for {key_field}.")
        return [], None

    combined_query_string = " OR ".join(query_strings)
    indices_str = ",".join(relevant_indices)
    target_url = f"{BASE_URL}/{indices_str}/_search"

    payload = {
        "size": 0, # We don't want hits, just aggregations
        "query": {
            "bool": {
                "must": [
                    {"query_string": {"query": combined_query_string}},
                    {
                        "range": {
                            "@timestamp": {
                                "gte": f"now-{days_to_query}d/d",
                                "lte": "now/d"
                            }
                        }
                    }
                ]
            }
        },
        "aggs": {
            "unique_values": {
                "terms": {"size": 1000} # Field name will be added below
            }
        }
    }

    # --- START OF FIX ---
    # --- Attempt 1: Try the .keyword field ---
    aggregation_field = f"{key_field}.keyword"
    payload["aggs"]["unique_values"]["terms"]["field"] = aggregation_field
    try:
        response = requests.post(
            target_url,
            auth=(USERNAME, PASSWORD),
            headers={"Content-Type": "application/json"},
            json=payload,
            verify=False,
            timeout=20 # Give aggregations a bit more time
        )
        response.raise_for_status()
        data = response.json()
        buckets = data.get("aggregations", {}).get("unique_values", {}).get("buckets", [])
        if buckets:
            values = [bucket["key"] for bucket in buckets if bucket.get("key") is not None]
            print(f" Found {len(values)} unique values using field '{aggregation_field}'.")
            return sorted(values), aggregation_field
        print(f" No values found with '{aggregation_field}', retrying with base field '{key_field}'...")
    except Exception as e:
        print(f" Warning: Aggregation on '{aggregation_field}' failed. Retrying with base field...")

    # --- Attempt 2: Try the base field ---
    aggregation_field = key_field
    payload["aggs"]["unique_values"]["terms"]["field"] = aggregation_field
    try:
        response = requests.post(
            target_url, auth=(USERNAME, PASSWORD), headers={"Content-Type": "application/json"},
            json=payload, verify=False, timeout=20
        )
        response.raise_for_status()
        data = response.json()
        buckets = data.get("aggregations", {}).get("unique_values", {}).get("buckets", [])
        if buckets:
            values = [bucket["key"] for bucket in buckets if bucket.get("key") is not None]
            print(f" Found {len(values)} unique values using field '{aggregation_field}'.")
            return sorted(values), aggregation_field
        # If we are here, both attempts failed to find buckets
        print(f" Found 0 unique values using field '{aggregation_field}'.")
        return [], aggregation_field # Return the field anyway, in case it's just empty
    except Exception as e:
        if "parsing_exception" in str(e) or "aggregation_execution_exception" in str(e):
            print(f"⚠️ Field '{key_field}' is not aggregatable. Skipping filter.")
        else:
            print(f"❌ Error fetching unique values for '{key_field}': {e}")
        return [], None
    # --- END OF FIX ---

# ==== Entity-Centric Resolution Service ====

def _get_nested_value(data, path):
    """Return a dotted-path value without raising for sparse event schemas."""
    value = data
    for part in path.split('.'):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value


def _as_values(value):
    """Normalise scalar/list values for aggregation and relationship building."""
    if value is None:
        return []
    if isinstance(value, (str, int, float, bool)):
        text = str(value).strip()
        return [text] if text else []
    if isinstance(value, list):
        values = []
        for item in value:
            values.extend(_as_values(item))
        return values
    return []


class _UnionFind:
    def __init__(self):
        self.parent = {}
        self.rank = {}

    def add(self, value):
        if value not in self.parent:
            self.parent[value] = value
            self.rank[value] = 0

    def find(self, value):
        self.add(value)
        if self.parent[value] != value:
            self.parent[value] = self.find(self.parent[value])
        return self.parent[value]

    def union(self, left, right):
        left_root = self.find(left)
        right_root = self.find(right)
        if left_root == right_root:
            return left_root
        if self.rank[left_root] < self.rank[right_root]:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        if self.rank[left_root] == self.rank[right_root]:
            self.rank[left_root] += 1
        return left_root


def load_local_elasticsearch_credentials():
    """Load Elasticsearch credentials from config/secrets.toml (legacy .streamlit fallback)."""
    project_root = Path(__file__).resolve().parents[1]
    candidates = [
        project_root / "config" / "secrets.toml",
        project_root / ".streamlit" / "secrets.toml",
    ]
    secrets_path = next((path for path in candidates if path.exists()), None)
    if secrets_path is None:
        raise RuntimeError(
            "Missing secrets file. Expected config/secrets.toml "
            "(or legacy .streamlit/secrets.toml)."
        )

    in_credentials = False
    credentials = {}
    for raw_line in secrets_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            in_credentials = line == "[credentials]"
            continue
        if in_credentials and "=" in line:
            key, value = line.split("=", 1)
            credentials[key.strip()] = value.strip().strip('"').strip("'")

    username = credentials.get("USERNAME")
    password = credentials.get("PASSWORD")
    if not username or not password:
        raise RuntimeError("Elasticsearch USERNAME and PASSWORD are required in local secrets.")
    return username, password


class EntityResolutionService:
    """Build deterministic entity profiles from the configured security sources.

    Exact, case-insensitive and safe hostname aliases are merged automatically.
    Ambiguous fuzzy matches remain review suggestions, so similarly named assets are
    never silently collapsed into a single entity.
    """

    def __init__(self, base_url, username, password, query_map=QUERY_MAP, entity_config=ENTITY_RESOLUTION):
        self.base_url = base_url.rstrip("/")
        self.auth = (username, password)
        self.query_map = query_map
        self.config = entity_config
        self.timeout = 45
        self._catalog_ready = False
        self._entities = {}
        self._entity_order = []
        self._relations = defaultdict(list)
        self._warnings = []

    def _time_policy(self, index_pattern):
        if index_pattern.startswith("wazuh-states-inventory-"):
            return "snapshot"
        if index_pattern.startswith("wazuh-states-vulnerabilities-"):
            return "vulnerability"
        return "event"

    def _rules_for(self, index_pattern, subcategory=""):
        rules = [
            rule for rule in self.config["field_rules"]
            if index_pattern.startswith(rule["index_prefix"])
        ]
        # In O365 events agent.name is the Wazuh collector (cyberaudit), not the
        # affected user or device.  It must not become an endpoint identity.
        if subcategory == "O365":
            rules = [rule for rule in rules if rule["role"] == "person_alias"]
        return rules

    def _base_query(self, queries, policy):
        must = [{
            "bool": {
                "should": [{"query_string": {"query": query["query"]}} for query in queries],
                "minimum_should_match": 1,
            }
        }]
        if policy == "event":
            must.append({"range": {"@timestamp": dict(
                gte=self.config["event_window"]["start"],
                lte=self.config["event_window"]["end"],
            )}})
        elif policy == "vulnerability":
            must.append({"range": {"vulnerability.detected_at": {
                "gte": f"now-{self.config['vulnerability_window_days']}d/d",
                "lte": "now",
            }}})
        return {"bool": {"must": must}}

    def _post(self, index_pattern, payload):
        response = requests.post(
            f"{self.base_url}/{index_pattern}/_search",
            auth=self.auth,
            headers={"Content-Type": "application/json"},
            json=payload,
            verify=False,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def _is_ignored(self, value):
        normalized = value.strip().casefold()
        if normalized in self.config["ignored_identity_values"]:
            return True
        compact_mac = re.sub(r"[^0-9a-f]", "", normalized)
        return bool(compact_mac) and len(compact_mac) == 12 and compact_mac in {"0" * 12, "f" * 12}

    def _canonical_system_alias(self, value):
        alias = value.strip().casefold()
        if "@" in alias and not alias.startswith("serviceprincipal_"):
            alias = alias.split("@", 1)[0]

        parts = alias.split(".")
        if len(parts) >= 2 and parts[-1] in self.config["safe_hostname_domains"]:
            alias = parts[0]

        for prefix in self.config["safe_hostname_prefixes"]:
            if alias.startswith(prefix) and len(alias) > len(prefix):
                alias = alias[len(prefix):]
                break
        return alias

    @staticmethod
    def _canonical_person_alias(value):
        alias = value.strip().casefold()
        if "@" in alias:
            return alias.split("@", 1)[0]
        return alias

    def _node_for(self, role, field, value):
        if self._is_ignored(value):
            return None
        if role in {"system_alias", "monitor_alias"}:
            canonical = self._canonical_system_alias(value)
            return f"system:alias:{canonical}" if canonical else None
        if role in {"system_id", "monitor_id"}:
            canonical = value.strip().casefold()
            return f"system:id:{field}:{canonical}" if canonical else None
        if role in {"person_alias", "endpoint_user"}:
            canonical = self._canonical_person_alias(value)
            return f"identity:alias:{canonical}" if canonical else None
        return None

    def _grouped_queries(self):
        grouped = {}
        for category, subcategories in self.query_map.items():
            for subcategory, queries in subcategories.items():
                for query in queries:
                    policy = self._time_policy(query["index"])
                    key = (category, subcategory, query["index"], policy)
                    group = grouped.setdefault(key, {
                        "id": " | ".join(key),
                        "category": category,
                        "subcategory": subcategory,
                        "index": query["index"],
                        "policy": policy,
                        "queries": [],
                    })
                    group["queries"].append(query)

        # Discovery-only sources contribute relationship evidence without
        # changing the configured category summary tables.
        for source in self.config.get("discovery_sources", []):
            policy = source.get("policy", self._time_policy(source["index"]))
            key = (source["category"], source["subcategory"], source["index"], policy)
            group = grouped.setdefault(key, {
                "id": " | ".join(key),
                "category": source["category"],
                "subcategory": source["subcategory"],
                "index": source["index"],
                "policy": policy,
                "queries": [],
            })
            group["queries"].append({"query": source["query"]})
        return list(grouped.values())

    def _register_observation(self, observations, seen, group, field, role, value, count=0):
        node = self._node_for(role, field, value)
        if not node:
            return None
        key = (node, group["id"], field, value)
        if key not in seen:
            seen.add(key)
            observations.append({
                "node": node,
                "category": group["category"],
                "subcategory": group["subcategory"],
                "index": group["index"],
                "field": field,
                "role": role,
                "value": value,
                "count": count,
            })
        return node

    def _discover_terms(self, group, rules, observations, seen, union_find):
        # Composite aggregations page through every distinct value.  A regular
        # terms aggregation would only expose the most frequent 1,000 entities.
        for rule in rules:
            after_key = None
            try:
                while True:
                    composite = {
                        "size": self.config["discovery_terms_size"],
                        "sources": [{"value": {"terms": {"field": rule["aggregation_field"]}}}],
                    }
                    if after_key:
                        composite["after"] = after_key
                    response = self._post(group["index"], {
                        "size": 0,
                        "query": self._base_query(group["queries"], group["policy"]),
                        "aggs": {"all_values": {"composite": composite}},
                    })
                    aggregation = response.get("aggregations", {}).get("all_values", {})
                    for bucket in aggregation.get("buckets", []):
                        value = str(bucket.get("key", {}).get("value", "")).strip()
                        if not value:
                            continue
                        node = self._register_observation(
                            observations, seen, group, rule["field"], rule["role"], value,
                            bucket.get("doc_count", 0),
                        )
                        if node:
                            union_find.add(node)
                    after_key = aggregation.get("after_key")
                    if not after_key:
                        break
            except requests.RequestException as error:
                self._warnings.append(
                    f"Could not discover {rule['field']} for {group['subcategory']}: {type(error).__name__}"
                )

    def _link_records(self, group, rules, observations, seen, union_find, relationship_pairs):
        source_fields = sorted({rule["field"] for rule in rules} | {
            "data.office365.DeviceProperties",
            "data.win.eventdata.targetUserName",
        })
        payload = {
            "size": self.config["record_link_sample_size"],
            "_source": source_fields,
            "query": self._base_query(group["queries"], group["policy"]),
        }
        if group["policy"] == "event":
            payload["sort"] = [{"@timestamp": {"order": "desc"}}]
        elif group["policy"] == "vulnerability":
            payload["sort"] = [{"vulnerability.detected_at": {"order": "desc"}}]

        try:
            response = self._post(group["index"], payload)
        except requests.RequestException as error:
            self._warnings.append(f"Could not link sampled records for {group['subcategory']}: {type(error).__name__}")
            return

        for hit in response.get("hits", {}).get("hits", []):
            source = hit.get("_source", {})
            system_nodes = []
            person_nodes = []
            for rule in rules:
                for value in _as_values(_get_nested_value(source, rule["field"])):
                    node = self._register_observation(
                        observations, seen, group, rule["field"], rule["role"], value,
                    )
                    if not node:
                        continue
                    union_find.add(node)
                    if rule["role"] in {"system_alias", "system_id", "monitor_alias", "monitor_id"}:
                        system_nodes.append(node)
                    elif rule["role"] in {"person_alias", "endpoint_user"}:
                        person_nodes.append(node)

            # A Wazuh/Windows/AIM record may contain several aliases and durable
            # ids for one endpoint.  This is strong evidence and can be merged.
            for node in system_nodes[1:]:
                union_find.union(system_nodes[0], node)
            # A username mentioned in an alert is not automatically the endpoint
            # owner.  Only an identical, normalized endpoint/user alias is linked
            # here; other user observations remain separate profiles.
            for system_node in set(system_nodes):
                for person_node in set(person_nodes):
                    if system_node.rsplit(":", 1)[-1] == person_node.rsplit(":", 1)[-1]:
                        relationship_pairs.add((system_node, person_node, "same normalized alias"))

            # O365 records encode the device as Name/Value property pairs.  A
            # DisplayName is direct identity-to-device evidence.  The profiles
            # are combined later with the other trusted evidence types, while
            # retaining their original aliases and fields for display.
            office365 = _get_nested_value(source, "data.office365") or {}
            user_id = office365.get("UserId") if isinstance(office365, dict) else None
            properties = office365.get("DeviceProperties", []) if isinstance(office365, dict) else []
            if user_id and isinstance(properties, list):
                user_node = self._register_observation(
                    observations, seen, group, "data.office365.UserId", "person_alias", str(user_id),
                )
                for item in properties:
                    if not isinstance(item, dict) or item.get("Name") != "DisplayName":
                        continue
                    display_name = str(item.get("Value", "")).strip()
                    device_node = self._register_observation(
                        observations, seen, group,
                        "data.office365.DeviceProperties.Value", "system_alias", display_name,
                    )
                    if user_node and device_node:
                        union_find.add(user_node)
                        union_find.add(device_node)
                        relationship_pairs.add((device_node, user_node, "O365 sign-in device"))

    def _infer_upn_device_token_relationships(self, observations, relationship_pairs):
        """Relate a CSPM UPN to an endpoint only for a strict naming convention.

        Some managed endpoint names intentionally embed their assigned user's
        account, for example ``51-xiotz-harleen-dell``.  That is useful evidence
        for investigation, but it is not proof that the UPN and hostname are
        the same identifier.  It is trusted to form one investigation entity
        only when the UPN local part is a whole, sufficiently long device-name
        segment on a Wazuh inventory endpoint.  A loose substring or fuzzy match
        never creates this relationship.
        """
        policy = self.config["upn_device_token_link"]
        minimum_length = policy["minimum_user_token_length"]
        minimum_segments = policy["minimum_device_name_segments"]

        upn_nodes = defaultdict(set)
        upns_by_token = defaultdict(set)
        for observation in observations:
            if observation["field"] != "data.office365.UserId" or observation["role"] != "person_alias":
                continue
            upn = observation["value"].strip().casefold()
            if "@" not in upn:
                continue
            token = self._canonical_person_alias(upn)
            if len(token) < minimum_length:
                continue
            upn_nodes[token].add(observation["node"])
            upns_by_token[token].add(upn)

        # The same local part in different domains is ambiguous.  It remains a
        # separate identity mapping decision rather than an automatic endpoint
        # relationship.
        unambiguous_upn_nodes = {
            token: next(iter(nodes))
            for token, nodes in upn_nodes.items()
            if len(nodes) == 1 and len(upns_by_token[token]) == 1
        }
        if not unambiguous_upn_nodes:
            return

        managed_system_nodes = {
            observation["node"]
            for observation in observations
            if observation["role"] == "system_alias"
            and observation["index"].startswith("wazuh-states-inventory-")
        }
        for system_node in managed_system_nodes:
            canonical_alias = system_node.removeprefix("system:alias:")
            segments = [segment for segment in re.split(r"[^a-z0-9]+", canonical_alias) if segment]
            if len(segments) < minimum_segments:
                continue
            for token in set(segments):
                user_node = unambiguous_upn_nodes.get(token)
                if user_node:
                    relationship_pairs.add((
                        system_node,
                        user_node,
                        "UPN user token in managed device name (high confidence)",
                    ))

    @staticmethod
    def _entity_label(aliases, values_by_field):
        system_aliases = sorted(set(aliases.get("system_alias", [])) | set(aliases.get("monitor_alias", [])))
        identity_aliases = sorted(set(aliases.get("person_alias", [])) | set(aliases.get("endpoint_user", [])))
        durable_ids = sorted(set(aliases.get("system_id", [])) | set(aliases.get("monitor_id", [])))
        preferred_fields = (
            "agent.name", "host.name", "host.hostname", "data.win.system.computer",
            "data.os.hostname", "node.hostname", "monitor.name", "data.office365.UserId",
        )
        candidates = []
        for field in preferred_fields:
            if values_by_field.get(field):
                candidates = list(values_by_field[field])
                break
        candidates = candidates or system_aliases or identity_aliases or durable_ids or ["Unknown entity"]

        def display_rank(item):
            if item.istitle():
                casing = 0
            elif item.isupper():
                casing = 2
            elif item.islower():
                casing = 3
            else:
                casing = 1
            return (casing, len(item), item.casefold())

        return min(candidates, key=display_rank)

    def _add_review_matches(self):
        systems = [entity for entity in self._entities.values() if entity["type"] == "system"]
        for position, left in enumerate(systems):
            left_key = left["label"].casefold()
            for right in systems[position + 1:]:
                right_key = right["label"].casefold()
                score = 0.0
                if not any(character.isdigit() for character in left_key + right_key):
                    score = SequenceMatcher(None, left_key, right_key).ratio()
                left_without_monitor_number = re.sub(r"-\d+$", "", left_key)
                right_without_monitor_number = re.sub(r"-\d+$", "", right_key)
                if left_without_monitor_number == right_key or right_without_monitor_number == left_key:
                    score = max(score, 0.93)
                for suffix in self.config["review_only_suffixes"]:
                    if left_key.endswith(suffix) and left_key[:-len(suffix)] == right_key:
                        score = max(score, 0.94)
                    if right_key.endswith(suffix) and right_key[:-len(suffix)] == left_key:
                        score = max(score, 0.94)
                if score >= 0.90 and left_key != right_key:
                    match = {"entity_id": right["id"], "label": right["label"], "score": round(score, 2)}
                    reciprocal = {"entity_id": left["id"], "label": left["label"], "score": round(score, 2)}
                    left["review_matches"].append(match)
                    right["review_matches"].append(reciprocal)

    def build_catalog(self, force=False):
        if self._catalog_ready and not force:
            return self.catalog()

        self._warnings = []
        observations = []
        seen_observations = set()
        union_find = _UnionFind()
        relationship_pairs = set()

        for group in self._grouped_queries():
            rules = self._rules_for(group["index"], group["subcategory"])
            self._discover_terms(group, rules, observations, seen_observations, union_find)
            self._link_records(group, rules, observations, seen_observations, union_find, relationship_pairs)

        self._infer_upn_device_token_relationships(observations, relationship_pairs)

        # A real-world entity may have a system name, an account UPN, and one or
        # more product-specific IDs.  Combine only deterministic links before
        # materialising profiles so the left navigation contains one entity card
        # with sources from every category.  Fuzzy/review suggestions never
        # enter this union.
        merge_reasons = set(self.config["merge_relationship_reasons"])
        for left_node, right_node, reason in relationship_pairs:
            if reason in merge_reasons:
                union_find.union(left_node, right_node)

        by_root = defaultdict(list)
        for observation in observations:
            by_root[union_find.find(observation["node"])].append(observation)

        self._entities = {}
        node_to_entity = {}
        for root, component in by_root.items():
            aliases = defaultdict(set)
            values_by_field = defaultdict(set)
            sources = set()
            nodes = set()
            for observation in component:
                aliases[observation["role"]].add(observation["value"])
                values_by_field[observation["field"]].add(observation["value"])
                sources.add(f"{observation['category']} / {observation['subcategory']}")
                nodes.add(observation["node"])

            label = self._entity_label(aliases, values_by_field)
            if aliases.get("system_alias") or aliases.get("monitor_alias"):
                entity_type = "system"
            elif aliases.get("system_id") or aliases.get("monitor_id"):
                entity_type = "identifier"
            else:
                entity_type = "identity"
            entity_id = hashlib.sha1(root.encode("utf-8")).hexdigest()[:16]
            entity = {
                "id": entity_id,
                "label": label,
                "type": entity_type,
                "aliases": {role: sorted(values, key=str.casefold) for role, values in aliases.items()},
                "values_by_field": {field: sorted(values, key=str.casefold) for field, values in values_by_field.items()},
                "sources": sorted(sources),
                "nodes": nodes,
                "review_matches": [],
                "related": [],
            }
            self._entities[entity_id] = entity
            for node in nodes:
                node_to_entity[node] = entity_id

        self._relations = defaultdict(list)
        seen_relations = set()
        for left_node, right_node, reason in relationship_pairs:
            left_id = node_to_entity.get(left_node)
            right_id = node_to_entity.get(right_node)
            if not left_id or not right_id or left_id == right_id:
                continue
            relation_key = tuple(sorted((left_id, right_id))) + (reason,)
            if relation_key in seen_relations:
                continue
            seen_relations.add(relation_key)
            self._relations[left_id].append({"entity_id": right_id, "reason": reason})
            self._relations[right_id].append({"entity_id": left_id, "reason": reason})

        for entity_id, entity in self._entities.items():
            entity["related"] = [
                {"id": relation["entity_id"], "label": self._entities[relation["entity_id"]]["label"], "reason": relation["reason"]}
                for relation in self._relations[entity_id]
            ]
        self._add_review_matches()
        self._entity_order = sorted(
            self._entities,
            key=lambda entity_id: (
                {"system": 0, "identity": 1, "identifier": 2}[self._entities[entity_id]["type"]],
                self._entities[entity_id]["label"].casefold(),
            ),
        )
        self._catalog_ready = True
        return self.catalog()

    def catalog(self):
        if not self._catalog_ready:
            self.build_catalog()
        return {
            "entity_count": len(self._entity_order),
            "window": {
                "events": self.config["event_window"],
                "inventory": "Current Wazuh inventory snapshot (no event timestamp is stored)",
                "active_vulnerabilities": f"Last {self.config['vulnerability_window_days']} days by vulnerability.detected_at",
            },
            "warnings": list(dict.fromkeys(self._warnings)),
            "entities": [
                {
                    "id": entity["id"],
                    "label": entity["label"],
                    "type": entity["type"],
                    "sources": entity["sources"],
                    "aliases": entity["aliases"],
                    "related_count": len(entity["related"]),
                    "review_matches": entity["review_matches"],
                }
                for entity_id in self._entity_order
                for entity in [self._entities[entity_id]]
            ],
        }

    def _entity_scope(self, entity_id):
        scope = {entity_id}
        scope.update(
            relation["entity_id"] for relation in self._relations[entity_id]
            if relation["reason"] in self.config["merge_relationship_reasons"]
        )
        return scope

    def _entity_filter(self, entity_ids, index_pattern, subcategory):
        clauses = []
        for rule in self._rules_for(index_pattern, subcategory):
            values = sorted({
                value
                for entity_id in entity_ids
                for value in self._entities[entity_id]["values_by_field"].get(rule["field"], [])
            })
            if values:
                clauses.append({"terms": {rule["aggregation_field"]: values}})

        if subcategory == "O365":
            device_names = sorted({
                value
                for entity_id in entity_ids
                for value in self._entities[entity_id]["values_by_field"].get("data.office365.DeviceProperties.Value", [])
            })
            if device_names:
                clauses.append({"terms": {"data.office365.DeviceProperties.Value": device_names}})
        return {"bool": {"should": clauses, "minimum_should_match": 1}} if clauses else None

    @staticmethod
    def _format_value(value):
        if isinstance(value, (dict, list)):
            return json.dumps(value, ensure_ascii=False, sort_keys=True)
        return value

    def _aggregate_hits(self, hits, fields):
        selected_fields = [field for field in fields if field.casefold() not in {"@timestamp", "timestamp"}]
        rows = []
        for hit in hits:
            source = hit.get("_source", {})
            row = {}
            for field in selected_fields:
                value = _get_nested_value(source, field)
                if value is not None:
                    row[field] = self._format_value(value)
            if row:
                rows.append(row)

        usable_fields = [field for field in selected_fields if any(field in row for row in rows)][:5]
        counts = Counter()
        for row in rows:
            if all(field in row for field in usable_fields):
                counts[tuple(row[field] for field in usable_fields)] += 1
        if not usable_fields:
            return {"columns": ["Count"], "rows": [{"Count": len(hits)}] if hits else []}

        display_columns = [field.replace(".", " ").title() for field in usable_fields]
        table_rows = []
        for values, count in counts.most_common(20):
            table_rows.append(dict(zip(display_columns, values)) | {"Count": count})
        return {"columns": display_columns + ["Count"], "rows": table_rows}

    def summarize_entity(self, entity_id):
        if not self._catalog_ready:
            self.build_catalog()
        entity = self._entities.get(entity_id)
        if not entity:
            raise KeyError(entity_id)

        scope = self._entity_scope(entity_id)
        sections = defaultdict(list)
        warnings = []
        for category, subcategories in self.query_map.items():
            for subcategory, queries in subcategories.items():
                for query in queries:
                    entity_filter = self._entity_filter(scope, query["index"], subcategory)
                    if not entity_filter:
                        continue
                    policy = self._time_policy(query["index"])
                    base = self._base_query([query], policy)
                    base["bool"]["must"].append(entity_filter)
                    payload = {
                        "size": self.config["summary_max_hits"],
                        "track_total_hits": True,
                        "_source": query["fields"],
                        "query": base,
                    }
                    if policy == "event":
                        payload["sort"] = [{"@timestamp": {"order": "desc"}}]
                    elif policy == "vulnerability":
                        payload["sort"] = [{"vulnerability.detected_at": {"order": "desc"}}]
                    try:
                        response = self._post(query["index"], payload)
                    except requests.RequestException as error:
                        warnings.append(f"{query['name']}: {type(error).__name__}")
                        continue
                    hit_block = response.get("hits", {})
                    total = hit_block.get("total", 0)
                    if isinstance(total, dict):
                        total_value = total.get("value", 0)
                        total_relation = total.get("relation", "eq")
                    else:
                        total_value, total_relation = total, "eq"
                    hits = hit_block.get("hits", [])
                    if not total_value:
                        continue
                    sections[(category, subcategory)].append({
                        "title": query["name"],
                        "total_hits": total_value,
                        "total_relation": total_relation,
                        "returned_hits": len(hits),
                        "sample_limited": total_value > len(hits),
                        "table": self._aggregate_hits(hits, query["fields"]),
                    })

        return {
            "entity": {
                "id": entity["id"],
                "label": entity["label"],
                "type": entity["type"],
                "aliases": entity["aliases"],
                "sources": entity["sources"],
                "related": entity["related"],
                "review_matches": entity["review_matches"],
            },
            "scope_note": "Category summaries combine trusted system, device, and identity evidence into one entity.",
            "sections": [
                {"category": category, "subcategory": subcategory, "tables": tables}
                for (category, subcategory), tables in sorted(sections.items())
            ],
            "warnings": warnings,
        }


_entity_resolution_service = None


def get_entity_resolution_service():
    """Return the local, credential-backed entity service for the FastAPI UI."""
    global _entity_resolution_service
    if _entity_resolution_service is None:
        username, password = load_local_elasticsearch_credentials()
        _entity_resolution_service = EntityResolutionService(BASE_URL, username, password)
    return _entity_resolution_service


# ==== Main Application Logic ====
def main():
    # Import credentials from Streamlit secrets or environment
    # For CLI usage, we'll read from environment variables or hardcode (not recommended for production)
    import os

    # Try to get from environment variables first
    USERNAME = os.getenv("ES_USERNAME", "xiotz")
    PASSWORD = os.getenv("ES_PASSWORD", "L@b4man1!")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "AIzaSyBHqvFNL6A3xYb8-kurmTKeZrSo8ZtatZk")

    print("🚀 Welcome to the AI Security Analyst Tool 🚀")

    # ==== Initialize Gemini ====
    if genai is None:
        print("❌ google-generativeai is required for the interactive AI summarizer.")
        sys.exit(1)
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        print(f"❌ Error configuring Gemini: {e}")
        sys.exit(1)

    # --- Step 1: Select Main Category ---
    selected_sub_map = prompt_for_selection(QUERY_MAP, "Step 1: Select Data Source")

    # --- Step 2: Select Sub-Category ---
    selected_query_list = prompt_for_selection(selected_sub_map, "Step 2: Select Category")

    # --- Step 3a: Select Specific Queries ---
    selected_queries = prompt_for_multiple_selections(selected_query_list, "Step 3a: Select Queries to Run", key_name="name")

    # --- Step 3b: Select Fields ---
    # Aggregate all unique fields from the selected queries
    available_fields = sorted(list(set(field for query in selected_queries for field in query['fields'])))
    selected_fields = prompt_for_multiple_selections(available_fields, "Step 3b: Select Fields for Summary")

    # --- Step 4: Select Time Range ---
    days_to_query = prompt_for_days()

    # --- *** MODIFIED: Step 3c: Dynamic Value Filtering *** ---
    selected_key_values_map = {}
    key_field_map = {} # Stores the *working* field name (e.g., agent.name.keyword)

    # Find all unique key_fields from the user's selected queries
    key_fields_to_filter = sorted(list(set(q.get("key_field") for q in selected_queries if q.get("key_field"))))

    if key_fields_to_filter:
        print("\n--- Step 3c: Filter by Specific Values ---")
        for key_field in key_fields_to_filter:
            # Fetch unique values AND the field that worked
            unique_values, working_field = fetch_unique_values(key_field, selected_queries, days_to_query, USERNAME, PASSWORD)
            if not unique_values or not working_field:
                print(f" No values found for {key_field}, skipping filter.")
                continue

            # Store the field that worked
            key_field_map[key_field] = working_field

            # Prompt user to select from the fetched values
            selected_values = prompt_for_multiple_selections(unique_values, f"Select values for '{key_field}'")

            # If the user didn't select "ALL" or "None", store their choices
            if selected_values and len(selected_values) != len(unique_values):
                selected_key_values_map[key_field] = selected_values

    # ==== Fetch Data ====
    all_hits = []
    all_query_names = []
    print(f"\n⏳ Fetching data for {len(selected_queries)} queries...")

    for query_obj in selected_queries:
        query_name = query_obj['name']
        index_pattern = query_obj['index']
        query_string = query_obj['query']
        query_key_field = query_obj.get("key_field")

        target_url = URL_MAP.get(index_pattern)
        if not target_url:
            print(f"⚠️ Skipping query '{query_name}': No URL configured for index '{index_pattern}'.")
            continue

        all_query_names.append(query_name)

        # Build the Elasticsearch query payload
        must_clauses = [
            {"query_string": {"query": query_string}},
            {
                "range": {
                    "@timestamp": {
                        "gte": f"now-{days_to_query}d/d",
                        "lte": "now/d"
                    }
                }
            }
        ]

        # *** MODIFICATION: Use the 'working_field' stored in key_field_map ***
        if query_key_field and query_key_field in selected_key_values_map:
            filter_values = selected_key_values_map[query_key_field]
            filter_field = key_field_map.get(query_key_field) # Get the field that worked (e.g., agent.name.keyword)
            if filter_values and filter_field:
                must_clauses.append({"terms": {filter_field: filter_values}})
                print(f" Applying filter on '{filter_field}': {len(filter_values)} values")

        payload = {
            "size": 100, # Max 100 hits per query
            "sort": [{"@timestamp": {"order": "desc"}}],
            "_source": selected_fields, # Only fetch the fields the user selected
            "query": {
                "bool": {
                    "must": must_clauses
                }
            }
        }

        try:
            response = requests.post(
                target_url,
                auth=(USERNAME, PASSWORD),
                headers={"Content-Type": "application/json"},
                json=payload,
                verify=False, # ignores SSL certificate verification
                timeout=10 # *** MODIFICATION: Added 10s timeout ***
            )
            response.raise_for_status()
            data = response.json()
            hits = data.get("hits", {}).get("hits", [])
            print(f" ✔️ Found {len(hits)} hits for '{query_name}'")
            all_hits.extend(hits)
        except Exception as e:
            print(f"❌ Error fetching data for '{query_name}': {e}")

    # ==== Process Data and Generate Summary ====
    if not all_hits:
        print("\n⚠️ No results found for the selected queries and time range.")
        sys.exit(0)

    print(f"\n📊 Total hits retrieved: {len(all_hits)}. Preparing summary...")

    # --- *** NEW: Save full JSON results before truncating *** ---
    try:
        output_json_path = "raw_data_for_analysis.json"
        print(f"💾 Saving full {len(all_hits)} hits to {output_json_path}...")
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(all_hits, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"⚠️ Error saving raw JSON: {e}")

    # Prepare JSON for summarization
    truncated = shorten(json.dumps(all_hits, ensure_ascii=False), width=55000, placeholder="...")

    # ==== Gemini Prompt ====
    prompt = f"""
You are an AI Security Analyst.
Analyze the following data (latest {len(all_hits)} records) retrieved from {len(all_query_names)} selected queries for the past **{days_to_query} day(s)**.

**Queries Executed:**
- {', '.join(all_query_names)}

**User Requested Fields:**
- {', '.join(selected_fields)}

Provide a professional Markdown summary with:

1. **Overview** — High-level context of the retrieved data.
2. **Key Findings** — Summarize the most important events, alerts, or metrics by host, user, or rule.
3. **Trend Analysis** — Note any suspicious or repetitive patterns, or significant changes.
4. **Potential Threats / Warnings** — Flag any urgent items.
5. **Insights & Recommendations** — Suggest next steps, mitigations, or areas for further investigation.
6. **Visuals** - Use text icons (e.g., 🛡️, ⚠️, 📄, 💾) to make the report visually engaging.

JSON data subset:
{truncated}
"""

    # ==== Get summary from Gemini ====
    try:
        model = genai.GenerativeModel(GENIE_MODEL)
        response = model.generate_content(prompt)
        summary = response.text
    except Exception as e:
        print(f"❌ Error generating summary with Gemini: {e}")
        sys.exit(1)

    # === NEW LOGIC: Generate Per-Host JSON Summary ===
    host_summary_json_path = None # Initialize variable
    try:
        print("🧠 Asking AI to generate per-host JSON summary...")

        # --- *** MODIFIED: More verbose JSON prompt *** ---
        # Define the new, specific prompt for JSON output
        json_prompt = f"""
        Analyze the following JSON data. Your task is to act as a security analyst and create a detailed, per-host summary.
        The hosts are identified by fields like 'agent.name', 'winlog.computer_name', or 'node.hostname'.

        DATA:
        {truncated}

        Based on this data, return **ONLY** a valid JSON object.
        The JSON object should have hostnames as keys.
        Each value should be another JSON object containing a **verbose summary** for that host.

        Include the following fields for each host:
        1. "key_findings": A brief bullet list (as a string, use \\n for new lines) summarizing the most critical events (e.g., "- 5 failed logins\\n- High memory usage (90%)").
        2. "alerts_summary": A one-paragraph string summarizing all observed alerts for that host.
        3. "recommendation": A one-paragraph string with an actionable recommendation or remediation step.
        4. "risk_score": A simple (Low/Medium/High) risk score based on the data.
        
        Example Format:
        {{
          "host-A": {{
            "key_findings": "- 15 total alerts\\n- 2 critical errors (Rule 5001)\\n- High memory usage (85%)",
            "alerts_summary": "This host reported multiple critical errors related to system instability and high memory usage, suggesting a potential resource exhaustion issue or a misconfigured application.",
            "recommendation": "Investigate the process consuming high memory. Check application logs for the source of the critical errors. Consider rebooting or allocating more resources if legitimate.",
            "risk_score": "High"
          }},
          "host-B": {{
            "key_findings": "- 5 failed login attempts (Rule 6012)",
            "alerts_summary": "Observed 5 failed login attempts from IP 1.2.3.4, indicating a potential brute-force attempt.",
            "recommendation": "Check if IP 1.2.3.4 is known. If not, consider blocking this IP at the firewall. Monitor the user account for further suspicious activity.",
            "risk_score": "Medium"
          }}
        }}

        Return **NOTHING** else but the JSON object.
        """
        # --- *** END MODIFICATION *** ---


        # Make the second AI call
        json_response = model.generate_content(json_prompt)
        json_summary_raw = json_response.text

        # Clean the response (AI sometimes adds backticks)
        json_summary_cleaned = json_summary_raw.strip().strip("```json").strip("```")

        # Validate and save
        parsed_json = json.loads(json_summary_cleaned)
        host_summary_json_path = "ai_host_summary.json"
        with open(host_summary_json_path, "w", encoding="utf-8") as f:
            json.dump(parsed_json, f, indent=2, ensure_ascii=False)
        print(f"✅ Per-host JSON summary generated: {host_summary_json_path}")

    except Exception as json_gen_e:
        print(f"⚠️ Failed to generate or parse per-host JSON summary: {json_gen_e}")
        if 'json_summary_raw' in locals():
             print(f"Raw AI output for JSON: {json_summary_raw[:200]}...") # Log what went wrong
    # === END NEW LOGIC ===


    # ==== Save report ====
    output_path = f"ai_summary_report_{days_to_query}d.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(summary)

    print(f"\n✅ Summary report generated: {output_path}")
    print(f"✅ Full raw data saved to: {output_json_path}")
    if host_summary_json_path:
        print(f"✅ AI-generated host JSON saved to: {host_summary_json_path}")


if __name__ == "__main__":
    main()
