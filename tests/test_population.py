from soai import config, population


def test_population_sizes(pop26, pop25):
    assert len(pop26) == 612
    assert len(pop25) == 1127


def test_harmonised_columns_present(pop26):
    for c in ["year", "uses_ai", "ai_sentiment_3", "ai_favorable", "ai_complex_pos",
              "job_sat", "work_setting", "exp_band", "role_group", "org_size", "ai_tool_count"]:
        assert c in pop26.columns


def test_tool_count_bounded(pop26):
    s = pop26["ai_tool_count"].dropna()
    assert s.between(0, 30).all()


def test_esn_zoom(raw26):
    esn = population.build_population(raw26, 2026, industry=config.ESN_INDUSTRY)
    assert 0 < len(esn) < 612


def test_label_mentions_country_and_status():
    lab = population.population_label(2026, ("France",), config.ACTIVE_STATUSES)
    assert "France" in lab and "employees" in lab and "independents" in lab


def test_useful_columns_keep_what_the_app_needs(raw26):
    small = population.useful_columns(raw26)
    assert small.shape[1] < raw26.shape[1]
    assert len(population.build_population(small, 2026)) == 612
    for c in ["AISelect", "LLMHaveWorkedWith", "KnowAgentDelegate", "RoleFunctions", "DevIDEAdmired", "LearnAIHow"]:
        assert c in small.columns
