from django.contrib.auth.models import User
from django.db import models
from django.core.validators import MinLengthValidator
from django.urls import reverse

from Item.models import Item


class Conversation(models.Model):
    """Conversation model for buyer-seller communication."""
    item = models.ForeignKey(
        Item, 
        related_name='conversations', 
        on_delete=models.CASCADE,
        help_text="Item being discussed"
    )
    members = models.ManyToManyField(
        User, 
        related_name='conversations',
        help_text="Conversation participants"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this conversation is active"
    )

    class Meta:
        ordering = ('-modified_at',)
        indexes = [
            models.Index(fields=['modified_at']),
            models.Index(fields=['item']),
            models.Index(fields=['is_active']),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=['item'],
                condition=models.Q(is_active=True),
                name='one_active_conversation_per_item'
            )
        ]

    def __str__(self) -> str:
        return f'Conversation for item {self.item.name}'
    
    def get_absolute_url(self):
        """Get the URL for this conversation."""
        return reverse('conversation:detail', kwargs={'pk': self.pk})
    
    @property
    def last_message(self):
        """Get the last message in this conversation."""
        return self.messages.first()
    
    @property
    def unread_messages_count(self):
        """Count unread messages for current user (would need user context)."""
        # This would need to be implemented with a proper read tracking system
        return self.messages.filter(is_read=False).count()


class ConversationMessage(models.Model):
    """Individual message within a conversation."""
    conversation = models.ForeignKey(
        Conversation, 
        related_name='messages', 
        on_delete=models.CASCADE,
        help_text="Parent conversation"
    )
    content = models.TextField(
        validators=[MinLengthValidator(1)],
        help_text="Message content (minimum 1 character)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(
        User, 
        related_name='created_messages', 
        on_delete=models.CASCADE,
        help_text="Message author"
    )
    is_read = models.BooleanField(
        default=False,
        help_text="Whether this message has been read"
    )
    edited_at = models.DateTimeField(
        null=True, 
        blank=True,
        help_text="When this message was last edited"
    )

    class Meta:
        ordering = ('-created_at',)
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
            models.Index(fields=['created_by']),
            models.Index(fields=['is_read']),
        ]

    def __str__(self) -> str:
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f'Message by {self.created_by.username}: {content_preview}'
    
    def mark_as_read(self):
        """Mark this message as read."""
        if not self.is_read:
            self.is_read = True
            self.save(update_fields=['is_read'])
    
    @property
    def is_edited(self) -> bool:
        """Check if this message has been edited."""
        return self.edited_at is not None
