# Synthetic-string tests only (no opinion text). Run: python3 -m pytest -q test_rules_m3_13.py
from rules_m3_13 import *
def P(v,p,nom=None,name=None): return cite_patterns(v,p,nom), name_pattern(name)
def test_normalise():
    assert normalise("over-\n  ruled  \u201cX\u201d") == 'overruled "X"'
    assert normalise("well-known") == "well-known"
def test_r1_window():
    c,n = P(163,537,name="Plessy")
    t = normalise("We hold that Plessy v. Ferguson, 163 U. S. 537, is overruled.")
    r = evaluate_pair(t,c,n); assert r["B0"] and r["R1"] and r["R2"] and r["R3"] and r["R1_cite_only"]
def test_window_limit():
    c,n = P(163,537)
    t = "163 U. S. 537 " + "x"*301 + " overruled"
    assert not evaluate_pair(t,c,n)["R1"]
    t2 = "163 U. S. 537 " + "x"*290 + " overruled"
    assert evaluate_pair(t2,c,n)["R1"]
def test_terms():
    for w in ["overrule","overruled","overrules","overruling","no longer good law","abandon","abandoned","abandons","abandoning","disapprove","disapproved","disapproves","disapproving"]:
        assert R1_TERMS.search("we "+w+" it")
    for w in ["overruler","abandonment","disapproval","distinguish"]:
        assert not R1_TERMS.search("the "+w+" here")
    assert R3_TERMS.search("we decline to follow") and R3_TERMS.search("limited that case to its facts") and R3_TERMS.search("did not follow")
def test_name_stop_and_case():
    assert name_pattern("United States") is None and name_pattern("Ox") is None
    c,n = P(None,None,name="Roe")
    assert not evaluate_pair(normalise("the roe deer was overruled"),c,n)["B0"]
    assert evaluate_pair(normalise("Roe is overruled"),c,n)["R1"]
def test_nominative():
    c,n = P(None,None,nom=(19,"How",393))
    assert evaluate_pair(normalise("Dred Scott, 19 How. 393, we disapprove"),c,n)["R1"]
def test_r2_sentence():
    c,n = P(163,537)
    t = normalise("The case is 163 U. S. 537. Mr. Smith argued. It was overruled long ago in another matter.")
    r = evaluate_pair(t,c,n); assert r["R1"] and not r["R2"]
    t2 = normalise("See Smith v. Jones, 163 U. S. 537, which we now overrule.")
    assert evaluate_pair(t2,c,n)["R2"]
def test_no_span():
    c,n = P(1,1)
    assert evaluate_pair("overruled",c,n) == {"B0":False,"R1":False,"R2":False,"R3":False,"R1_cite_only":False}
