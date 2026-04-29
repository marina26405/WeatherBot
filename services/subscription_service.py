from database.db import (
    create_subscription,
    deactivate_subscription,
    get_subscription_by_id,
    get_subscriptions_by_user_id,
    subscription_exists,
)


class SubscriptionService:
    """Contains business logic for user weather subscriptions."""

    @staticmethod
    def subscribe(user_id, city_id, notification_time):
        """Creates a subscription if the same one does not exist."""
        if subscription_exists(user_id, city_id, notification_time):
            return False

        create_subscription(user_id, city_id, notification_time)
        return True

    @staticmethod
    def unsubscribe(subscription_id, user_id):
        """Deactivates a selected user subscription."""
        deactivate_subscription(subscription_id, user_id)

    @staticmethod
    def get_subscriptions(user_id):
        """Returns all active subscriptions of the selected user."""
        return get_subscriptions_by_user_id(user_id)

    @staticmethod
    def get_subscription_by_id(subscription_id, user_id):
        """Returns one subscription by its id and user id."""
        return get_subscription_by_id(subscription_id, user_id)
