from rest_framework import serializers

from learning_logs.models import Entry, Topic


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = ["id", "text", "date_added", "owner"]
        read_only_fields = ["id", "date_added", "owner"]


class EntrySerializer(serializers.ModelSerializer):
    topic = serializers.PrimaryKeyRelatedField(queryset=Topic.objects.none())

    class Meta:
        model = Entry
        fields = ["id", "topic", "text", "date_added"]
        read_only_fields = ["id", "date_added"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request is not None and request.user.is_authenticated:
            self.fields["topic"].queryset = Topic.objects.filter(owner=request.user)
