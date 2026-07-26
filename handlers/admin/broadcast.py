"""
Admin broadcast system: text, photo, video, animation, document with caption;
supports forward-or-copy, shows progress/success/failed, and can be cancelled.
"""
from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from filters.is_owner import IsOwner
from keyboards.admin_kb import back_to_admin_kb, broadcast_confirm_kb
from services.broadcast_service import broadcast_message
from services.user_service import get_all_user_ids
from states.admin_states import BroadcastState
from utils.formatting import bold, quote_block

router = Router(name="admin_broadcast")
router.message.filter(IsOwner())
router.callback_query.filter(IsOwner())


@router.callback_query(F.data == "admin:broadcast")
async def start_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(BroadcastState.waiting_content)
    text = (
        f"{bold('📢 Broadcast')}\n\n"
        f"{quote_block('Send the content to broadcast: text, photo, video, animation, or document (with optional caption).')}"
    )
    await callback.message.edit_text(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()


@router.message(BroadcastState.waiting_content)
async def receive_broadcast_content(message: Message, state: FSMContext) -> None:
    await state.update_data(source_chat_id=message.chat.id, source_message_id=message.message_id)
    await state.set_state(BroadcastState.waiting_confirmation)

    user_ids = await get_all_user_ids(active_only=True)
    text = (
        f"{bold('📢 Confirm Broadcast')}\n\n"
        f"{quote_block(f'This will be sent to {len(user_ids)} user(s). Proceed?')}"
    )
    await message.answer(text, reply_markup=broadcast_confirm_kb(), parse_mode="HTML")


@router.callback_query(F.data == "admin:broadcast_cancel")
async def cancel_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    text = f"{bold('❌ Broadcast Cancelled')}"
    await callback.message.edit_text(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:broadcast_send")
async def send_broadcast(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    data = await state.get_data()
    await state.clear()

    await callback.message.edit_text(
        f"{bold('📢 Sending broadcast...')}\n\n{quote_block('This may take a while for large user bases.')}",
        parse_mode="HTML",
    )

    fake_message = await bot.forward_message(
        chat_id=callback.from_user.id,
        from_chat_id=data["source_chat_id"],
        message_id=data["source_message_id"],
        disable_notification=True,
    )
    # We use the forwarded copy owned by the admin's chat as the broadcast source
    success, failed = await broadcast_message(bot, fake_message, callback.from_user.id, forward=False)
    await bot.delete_message(chat_id=callback.from_user.id, message_id=fake_message.message_id)

    text = (
        f"{bold('✅ Broadcast Complete')}\n\n"
        f"{quote_block(f'Success: {success}' + chr(10) + f'Failed: {failed}')}"
    )
    await callback.message.answer(text, reply_markup=back_to_admin_kb(), parse_mode="HTML")
    await callback.answer()
