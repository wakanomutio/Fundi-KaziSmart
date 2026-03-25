def update_provider_rating(provider):
    qs = provider.review_set.all()
    count = qs.count()
    if count == 0:
        provider.avg_rating = 0
        provider.rating_count = 0
    else:
        provider.rating_count = count
        provider.avg_rating = sum(r.rating for r in qs) / count
    provider.save(update_fields=["avg_rating", "rating_count"])