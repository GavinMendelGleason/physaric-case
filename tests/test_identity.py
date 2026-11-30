from argus_case.identities import IdentityResolver
from argus_case.pseudonyms import Pseudonymizer


def test_pseudonym_is_stable_and_keyed():
    a = Pseudonymizer(b"a" * 32)
    b = Pseudonymizer(b"b" * 32)
    assert a.person("alice@enron.com") == a.person("alice@enron.com")
    assert a.person("alice@enron.com") != b.person("alice@enron.com")
    assert a.person("alice@enron.com").startswith("P_")
    assert a.organisation("enron.com").startswith("O_")


def test_identity_merges_same_name_same_org():
    r = IdentityResolver()
    r.add("john.smith@enron.com", "john smith")
    r.add("john.smith@ect.enron.com", "john smith")
    reps, stats = r.resolve()
    assert reps["john.smith@enron.com"] == reps["john.smith@ect.enron.com"]
    assert stats.resolved_people == 1


def test_identity_does_not_merge_across_orgs_or_single_names():
    r = IdentityResolver()
    r.add("john.smith@enron.com", "john smith")
    r.add("john.smith@example.com", "john smith")
    r.add("jsmith@enron.com", "john smith")
    r.add("john@enron.com", "john")
    reps, _ = r.resolve()
    assert reps["john.smith@enron.com"] != reps["john.smith@example.com"]
    assert reps["john.smith@enron.com"] != reps["jsmith@enron.com"]
